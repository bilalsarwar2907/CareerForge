import os
os.environ["ANONYMIZED_TELEMETRY"] = "False"
import json
import nltk
import numpy as np
from sentence_transformers import SentenceTransformer
from rank_bm25 import BM25Okapi
from careerforge.config import EMBED_MODEL, RETRIEVAL_TOP_K, RAG_INDEX_DIR
from careerforge.llm.prompts import RAG_ANSWER_PROMPT

nltk.download("punkt", quiet=True)
nltk.download("punkt_tab", quiet=True)


def sentence_aware_chunk(text: str, max_sentences: int = 5, overlap: int = 1) -> list:
    """Chunk by sentences, not words. Much better for retrieval."""
    sentences = nltk.sent_tokenize(text)
    chunks = []
    for i in range(0, len(sentences), max_sentences - overlap):
        chunk = " ".join(sentences[i:i + max_sentences])
        if chunk.strip():
            chunks.append(chunk)
    return chunks


class RAGService:
    """Owns the search index (vector + BM25) and answers questions with Claude."""

    def __init__(self, index_dir=RAG_INDEX_DIR):
        self.index_dir = index_dir
        self._embedder = None  # loaded on first use (lazy)
        self.vector_store = []  # list of {"text", "embedding", "source", "chunk"}
        self.bm25_corpus = []
        self.bm25_metadata = []
        self.bm25_index = None
        
    @property
    def embedder(self):
        """Load the embedding model only the first time it is needed."""
        if self._embedder is None:
            self._embedder = SentenceTransformer(EMBED_MODEL)
        return self._embedder

    def save_index(self):
        """Persist vector store and BM25 corpus to disk."""
        os.makedirs(self.index_dir, exist_ok=True)

        if self.vector_store:
            embeddings = np.array([item["embedding"] for item in self.vector_store])
            np.save(f"{self.index_dir}/embeddings.npy", embeddings)

            metadata = [{"text": item["text"], "source": item["source"], "chunk": item["chunk"]}
                        for item in self.vector_store]
            with open(f"{self.index_dir}/metadata.json", "w") as f:
                json.dump(metadata, f)

        print(f"[RAG] Index saved ({len(self.vector_store)} chunks)")

    def load_index(self):
        """Load vector store and BM25 corpus from disk if it exists."""
        emb_path = f"{self.index_dir}/embeddings.npy"
        meta_path = f"{self.index_dir}/metadata.json"

        if not (os.path.exists(emb_path) and os.path.exists(meta_path)):
            print("[RAG] No saved index found — starting fresh")
            return False

        embeddings = np.load(emb_path)
        with open(meta_path) as f:
            metadata = json.load(f)

        for i, item in enumerate(metadata):
            self.vector_store.append({
                "text": item["text"],
                "embedding": embeddings[i],
                "source": item["source"],
                "chunk": item["chunk"]
            })
            self.bm25_corpus.append(item["text"])
            self.bm25_metadata.append({"source": item["source"], "chunk_number": item["chunk"]})

        self._rebuild_bm25()
        print(f"[RAG] Index loaded ({len(self.vector_store)} chunks)")
        return True

    def _rebuild_bm25(self):
        tokenized = [c.lower().split() for c in self.bm25_corpus]
        self.bm25_index = BM25Okapi(tokenized)

    def index_document(self, filepath: str, title: str = None):
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read()

        source = title or os.path.basename(filepath)
        if any(item["source"] == source for item in self.vector_store):
            print(f"[RAG] '{source}' already indexed — skipping")
            return
        chunks = sentence_aware_chunk(text)
        embeddings = self.embedder.encode(chunks)

        for i, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
            self.vector_store.append({
                "text": chunk,
                "embedding": embedding,
                "source": source,
                "chunk": i
            })

        for i, chunk in enumerate(chunks):
            self.bm25_corpus.append(chunk)
            self.bm25_metadata.append({"source": source, "chunk_number": i})

        self._rebuild_bm25()
        print(f"Indexed {len(chunks)} chunks from '{source}'")
        self.save_index()

    def vector_search(self, query: str, n: int = 4) -> list:
        if not self.vector_store:
            return []
        query_embedding = self.embedder.encode([query])[0]
        scores = [
            float(np.dot(query_embedding, item["embedding"]) /
                  (np.linalg.norm(query_embedding) * np.linalg.norm(item["embedding"]) + 1e-8))
            for item in self.vector_store
        ]
        top_indices = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:n]
        return [
            {
                "text": self.vector_store[i]["text"],
                "source": self.vector_store[i]["source"],
                "chunk": self.vector_store[i]["chunk"],
                "method": "vector"
            }
            for i in top_indices
        ]

    def bm25_search(self, query: str, n: int = 4) -> list:
        if self.bm25_index is None:
            return []
        scores = self.bm25_index.get_scores(query.lower().split())
        top_indices = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:n]
        return [
            {
                "text": self.bm25_corpus[i],
                "source": self.bm25_metadata[i]["source"],
                "chunk": self.bm25_metadata[i]["chunk_number"],
                "method": "bm25",
                "score": scores[i]
            }
            for i in top_indices if scores[i] > 0
        ]

    def hybrid_search(self, query: str, n: int = 4) -> list:
        """Combine vector and BM25 results, deduplicate."""
        vector_results = self.vector_search(query, n)
        bm25_results = self.bm25_search(query, n)

        seen = set()
        combined = []
        for result in vector_results + bm25_results:
            key = (result["source"], result["chunk"])
            if key not in seen:
                seen.add(key)
                combined.append(result)

        return combined[:n]

    def answer(self, question: str) -> str:
        from careerforge.llm.client import call_claude  # lazy import — avoids hang with SentenceTransformer + PyTorch
        chunks = self.hybrid_search(question, n=RETRIEVAL_TOP_K)
        context = "\n\n".join([
            f"[Source: {c['source']}, chunk {c['chunk']}, method: {c['method']}]\n{c['text']}"
            for c in chunks
        ])

        prompt = RAG_ANSWER_PROMPT.format(context=context, question=question)
        return call_claude(prompt, max_tokens=1024)


# One shared service for the whole app; load persisted index on import
_service = RAGService()
_service.load_index()


# Old function names kept as thin wrappers — no caller changes
def index_document(filepath: str, title: str = None):
    return _service.index_document(filepath, title)


def answer_with_rag(question: str) -> str:
    return _service.answer(question)