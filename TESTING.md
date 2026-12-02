# How CareerForge is tested

A short, risk-based test plan. The rule: automate what is high risk and stable, test by hand what changes often or needs human judgement.

Python: 3.11 in CI (3.12 on my PC). `pytest` is in `requirements.txt`; test-only tools (`pytest-bdd`, `pytest-playwright`) are in `requirements-dev.txt`. CI installs both files on every run.

## Automated tests (run in CI on every push)

| Group | Folder | Count | What it checks | Why automated |
|---|---|---:|---|---|
| Unit tests | `tests/unit/` | 19 | small pieces: JSON from Claude's reply, text chunking, saving/listing applications, prompt scoring | fast, stable, catch mistakes early |
| API tests | `tests/api/` | 16 | login, register, wrong password = 401, no token = 401 on every protected route | security: high risk if it breaks |
| Integration test | `tests/integration/` | 1 | the whole 6-step workflow, with Claude faked | checks the parts work together |
| BDD tests | `tests/bdd/` | 6 | Gherkin scenarios: a user does not see other users' applications; a user sees their own; no token = no data; saving without login = 401; a new user gets an empty list; the saved count only counts your own | private data: high risk. Found bug 22 (red, then fixed) |
| UI tests | `tests/ui/` | 2 | Playwright opens the real Streamlit app in Chromium (Gherkin): all 5 tabs show; Job Match tab opens | the page a user really sees. On failure a screenshot and trace are saved |

**Total in CI: 44 tests** (19 + 16 + 1 + 6 + 2).

Claude calls are faked in all tests, so tests cost nothing and give the same result every time.

## Manual and exploratory tests

| What | Why by hand |
|---|---|
| Quality of CV analysis and match answers | AI output: needs human judgement |
| Match score stability (same CV + job, 3 runs) | real Claude calls cost money; run before changing prompts |
| Generated cover letters | may claim skills not in the CV: always read before sending |
| Streamlit screens and Swagger `/docs` | quick exploratory check after UI or API changes |
| Live job search on Remotive | needs real network; see Known gaps below |

## AI-assisted test design

I asked Claude to write Gherkin scenarios for the user story *"As a user I save job applications and only I can see them."* It suggested 7. I checked each one against the code and the requirement:

- **Kept 3** (now in `tests/bdd/`): saving without login is refused (401); a new user gets an empty list; the saved count only counts your own applications.
- **Dropped 2 duplicates:** "a user sees their own" and "a user does not see another user's" were already tested.
- **Dropped 2 that test features CareerForge does not have:** deleting another user's application (there is no delete route) and an admin who sees everything (there is no admin role).

Lesson: AI is fast at test ideas, but a tester must check each idea against the real system.

## Release rule

All CI groups green = OK to release. Any group red = stop and fix first.

- No test is skipped without a reason written in Known gaps below.
- A red test is never pushed to main, except the one planned red-then-green for bug 22 (red test first, then fix, so GitHub shows red then green as proof).

## Known gaps

- `test_search_jobs` (API tests) calls the real Remotive job site, so it needs network and can fail if that site is down. Fix planned: fake the Remotive response like Claude calls are faked, so CI never depends on an outside site. Until then, a CI failure only in this test is treated as a network issue, not a code bug. Live search is checked by hand instead (see Manual tests).
- The MCP tool `list_applications_tool` (Claude Desktop) still lists every user's applications. OK for local, single-user use; only the API filters by user.
- Applications saved from Streamlit, MCP or the workflow get no owner, so the API does not show them to anyone.
- No load or performance tests.
- CI runs on GitHub Actions. The JUnit XML reports use the same format Azure DevOps reads, but Azure DevOps itself is not set up.

## How to run

```bash
python -m pytest -q                 # all tests (44)
python -m pytest tests/bdd -v       # one group, with names
python -m pytest tests/ui -v        # browser tests only (needs Chromium once: python -m playwright install chromium)
```

Results of every CI run: GitHub → Actions → the run → Summary (one table per group). The raw JUnit XML files are saved as the `test-report` artifact.
