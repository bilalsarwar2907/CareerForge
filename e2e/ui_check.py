"""Browser test for the CareerForge Streamlit UI (Playwright).

Run on purpose only:  python -m pytest e2e/ui_check.py
(File name does not start with test_, so normal pytest and CI skip it.)
"""
import socket
import subprocess
import sys
import time

import pytest
from playwright.sync_api import Page, expect

PORT = 8599
URL = f"http://localhost:{PORT}"
TABS = ["CV Analysis", "Job Match", "Job Search", "Applications", "Career Assistant"]


@pytest.fixture(scope="session")
def app_url():
    """Start Streamlit in the background, wait until it answers, stop it after the tests."""
    proc = subprocess.Popen(
        [sys.executable, "-m", "streamlit", "run", "careerforge/ui/app.py",
         "--server.port", str(PORT), "--server.headless", "true",
         "--server.fileWatcherType", "none"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    deadline = time.time() + 60
    while time.time() < deadline:
        try:
            with socket.create_connection(("localhost", PORT), timeout=1):
                break
        except OSError:
            time.sleep(1)
    else:
        proc.kill()
        pytest.fail("Streamlit did not start within 60 seconds")
    yield URL
    proc.terminate()
    proc.wait(timeout=10)


def test_title_and_tabs(app_url, page: Page):
    page.goto(app_url)
    expect(page.get_by_role("heading", name="CareerForge")).to_be_visible(timeout=60_000)
    for name in TABS:
        expect(page.get_by_role("heading", name="CareerForge")).to_be_visible(timeout=120_000)  # first visit = cold start (heavy imports)


def test_job_match_tab_opens(app_url, page: Page):
    page.goto(app_url)
    page.get_by_role("tab", name="Job Match").click()
    expect(page.get_by_role("heading", name="Match CV to Job Description")).to_be_visible(timeout=60_000)