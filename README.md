# CareerForge

A career helper app built with the Claude API (Anthropic).
It reads your CV, compares it with a job, finds jobs, and keeps a list of your applications.

This is a learning project. I build it step by step and keep the code simple.

---

## What it can do

- **CV Analysis** – paste your CV and get a short summary, your skills and tips.
- **Job Match** – paste your CV and a job text and get a score, strengths and gaps.
- **Job Search** – find jobs from Remotive (remote jobs) and Adzuna (UK jobs).
- **Applications** – save the jobs you applied for (stored in SQLite).
- **Career Assistant** – ask career questions. Answers use my own career notes (RAG).

You can use it in three ways:
- **Streamlit** – a simple web page with 5 tabs.
- **REST API** – FastAPI with login (JWT token).
- **Claude Desktop** – through an MCP server.

---

## Tools used

| Part | Tool |
|---|---|
| AI model | Claude (Haiku by default) |
| Search in my notes (RAG) | sentence-transformers + numpy + BM25 |
| Job data | Remotive, Adzuna |
| Database | SQLite |
| Web page | Streamlit |
| API | FastAPI + JWT login |
| Claude Desktop | FastMCP |
| Tests | pytest, 44 tests (Claude calls are faked, so tests cost nothing) |
| Browser test | Playwright + Gherkin (2 tests, run in CI) |
| Run anywhere | Docker |
| Auto tests on GitHub | GitHub Actions + JUnit test report |

---

## Folders

```
careerforge/
├── config.py        settings in one place
├── logger.py        logs each Claude call and its cost
├── llm/             talks to Claude + all prompts
├── agent/           agent that can use tools
├── rag/             search in my career notes
├── tools/           job search + saved applications
├── pdf/             read a CV from a PDF
├── pipeline/        CareerService (match + CV analysis) and a 6-step workflow
├── api/             FastAPI app and login
├── mcp/             MCP server for Claude Desktop
└── ui/              Streamlit app
scripts/evaluate.py  tests different prompts
tests/               pytest tests: unit, api, integration, bdd, ui
```

**CareerService** is one class that does Job Match and CV Analysis.
Streamlit, the API and the workflow all use it, so the logic lives in one place.

---

## How to run it

You need Python 3.11 or 3.12.

```bash
git clone https://github.com/bilalsarwar2907/CareerForge.git
cd CareerForge
python -m venv .venv
.venv\Scripts\Activate.ps1          # Windows (on Mac/Linux: source .venv/bin/activate)
pip install -r requirements.txt
pip install -e .
```

Copy `.env.example` to `.env` and fill in your keys:

```
ANTHROPIC_API_KEY=your_key_here
DEFAULT_MODEL=claude-haiku-4-5-20251001
ADZUNA_APP_ID=your_app_id
ADZUNA_APP_KEY=your_app_key
JWT_SECRET_KEY=generate_your_own
```

Never commit your real `.env` (it is in `.gitignore`).

Make a `JWT_SECRET_KEY` with:
`python -c "import secrets; print(secrets.token_urlsafe(32))"`
The API will not start without it.

Start the Streamlit app:
```bash
python -m streamlit run careerforge/ui/app.py
```

Start the API (docs at http://localhost:8888/docs):
```bash
python -m uvicorn careerforge.api.main:app --port 8888
```

Run the tests:
```bash
python -m pytest -q
```

Run only the browser tests (needs Chromium once):
```bash
pip install -r requirements-dev.txt
python -m playwright install chromium
python -m pytest tests/ui
```

Run with Docker (it needs the same `.env` file):
```bash
docker compose up --build
```

---

## How I test it

| Test type | What it checks | Example |
|---|---|---|
| API tests | the API says yes **and** says no when it should | login OK = 200, wrong password = 401, no token = 401 |
| Mocked integrations | outside APIs are faked, so tests cost nothing | every Claude call, Adzuna job search (one API test still calls the real Remotive site, see TESTING.md) |
| BDD (Gherkin) | user stories written as scenarios | a user sees only their own applications |
| Browser test (Playwright) | the real web page in a real browser | title shows, all 5 tabs show, Job Match tab opens |
| CI on every push | all pytest tests run in GitHub Actions | results shown as a table on the run page |

- **Test report:** each test group writes a JUnit XML report. GitHub shows it as a table and keeps the file as an artifact. JUnit XML is the standard format that tools like Azure DevOps can read.
- **Browser test:** it starts the app itself, opens Chromium and finds elements by their role (heading, tab), the way a user sees them. It runs in CI on every push; if it fails, a screenshot and a trace are saved.
- **Lesson:** the only fix the browser test needed was a longer wait for the app's first (cold) start.

---

## Some choices I made

- **Settings in one file** – model names and paths come from `config.py`.
- **Safe JSON** – Claude's answer is read with `extract_json()`. If the JSON is broken, it asks Claude once to fix it.
- **Built-in retry** – I use the retry that comes with the Anthropic SDK instead of writing my own.
- **Simple RAG** – no vector database. Embeddings are saved as a numpy file. Search mixes meaning (vectors) and keywords (BM25).
- **Login on the API** – all API routes except register, login and health need a token.
- **Prompt test** – I tested 3 prompt styles on 20 examples and picked the best one.

| Prompt | Valid JSON | All fields | Score correct |
|---|---|---|---|
| V1 Zero-shot | 100% | 100% | **90%** |
| V2 Few-shot | 100% | 100% | 80% |
| V3 XML | 100% | 100% | 85% |

- **Now the app uses V4, a rubric.** Claude lists the job's requirements, marks each one met / partial / missing, and the score is counted from that. The same CV and job gave the same score 3 times in a row (71/71/71). V4 is not yet run on the 20 examples.
- **Fair seniority:** only experience in the job's own field counts as seniority. Age, total years or "overqualified" are never listed as a gap.

---

## Still to do

- Run the 20-example test on the V4 rubric prompt.
- Pin all package versions.

---

## Author

Bilal Sarwar – [github.com/bilalsarwar2907](https://github.com/bilalsarwar2907)
