SYSTEM_PROMPT = """
You are a professional career advisor.
When asked to return JSON, return ONLY valid JSON — no prose, no markdown fences.
"""

CV_ANALYSIS_PROMPT = """
Analyze this CV and return a JSON object with exactly this structure:
{{
  "summary": "2-3 sentence professional summary",
  "skills": ["skill1", "skill2", "skill3"],
  "recommendations": ["recommendation1", "recommendation2"]
}}

CV:
{cv_text}
"""
# Version A — Zero-shot
MATCH_PROMPT_V1 = """
Analyze this CV against this job description and return JSON only.
CV: {cv_text}
Job: {job_text}
Return: {{"score": 0-100, "strengths": [], "gaps": []}}
"""

# Version B — Few-shot
MATCH_PROMPT_V2 = """
Analyze CV-job fit. Examples:

CV: Senior Python dev, FastAPI, Docker | Job: Python backend dev
Output: {{"score": 88, "strengths": ["Python", "FastAPI", "Docker"], "gaps": ["No mention of tests"]}}

CV: Marketing manager, no tech skills | Job: React developer
Output: {{"score": 4, "strengths": [], "gaps": ["No React", "No JavaScript"]}}

Now analyze:
CV: {cv_text}
Job: {job_text}
Return JSON only: {{"score": 0-100, "strengths": [], "gaps": []}}
"""

# Version C — XML structure
MATCH_PROMPT_V3 = """
<task>Analyze fit between a CV and a job description.</task>
<instructions>
- Score 0-100 based on skill match
- List concrete strengths from CV matching job
- List concrete gaps where CV falls short
- Return JSON ONLY
</instructions>
<input>
<cv>{cv_text}</cv>
<job>{job_text}</job>
</input>
<format>{{"score": integer, "strengths": [strings], "gaps": [strings]}}</format>
"""

JOB_INFO_PROMPT = """
Extract the company name and job title from this job description. Return JSON only.
Job: {job_text}
Return: {{"company": "", "role": ""}}
If a value is not stated, use "Unknown".
"""

CV_EXTRACT_PROMPT = """Extract from this CV and return JSON only:
{
  "name": "full name",
  "skills": ["skill1", "skill2"],
  "experience_years": integer,
  "education": ["degree1"],
   "languages": ["lang1"]
}

Rules:
- skills: list every technical skill, tool and method named in the CV, once each,
  spelled exactly as in the CV. Do not merge, split, translate or rename them.
  Keep the order in which they appear in the CV.
- experience_years: if the CV states a number of years of experience in words
  (for example "more than 25 years"), use exactly that number. Only calculate
  from dates if no number is stated."""

COVER_LETTER_PROMPT = """Write a professional cover letter (3 paragraphs).
Candidate: {cv_json}
Job: {job_text}
Strengths to emphasize: {strengths}
Keep it under 300 words."""

RAG_ANSWER_PROMPT = """Answer this career question using ONLY the documents below.
After your answer, add a 'Sources:' section listing which documents you used.

Documents:
{context}

Question: {question}"""

PROMPT_REGISTRY = {
    "cv_analysis_v1": CV_ANALYSIS_PROMPT,
    "match_v1": MATCH_PROMPT_V1,
    "match_v2": MATCH_PROMPT_V2,
    "match_v3": MATCH_PROMPT_V3,
    "job_info": JOB_INFO_PROMPT,
}
MATCH_PROMPT_FINAL = MATCH_PROMPT_V1  # Winner: 90% accuracy on 20 test cases