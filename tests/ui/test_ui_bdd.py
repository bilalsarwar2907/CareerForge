"""BDD UI tests: the Streamlit app in a real browser (Playwright). Scenarios are in ui.feature."""
import socket
import subprocess
import sys
import time

import pytest
from playwright.sync_api import Page, expect
from pytest_bdd import scenarios, given, when, then, parsers

scenarios("ui.feature")

PORT = 8599
URL = f"http://localhost:{PORT}"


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


@given("the CareerForge app is open")
def app_is_open(app_url, page: Page):
    page.goto(app_url)
    # First visit = cold start (heavy imports), so wait up to 120 s for the page.
    expect(page.get_by_role("heading", name="CareerForge")).to_be_visible(timeout=120_000)


@when(parsers.parse('I click the tab "{name}"'))
def click_tab(page: Page, name):
    page.get_by_role("tab", name=name).click()


@then(parsers.parse('I see the title "{title}"'))
def see_title(page: Page, title):
    expect(page.get_by_role("heading", name=title)).to_be_visible()


@then(parsers.parse('I see the tabs "{tabs}"'))
def see_tabs(page: Page, tabs):
    for name in tabs.split(", "):
        expect(page.get_by_role("tab", name=name)).to_be_visible()


@then(parsers.parse('I see the heading "{heading}"'))
def see_heading(page: Page, heading):
    expect(page.get_by_role("heading", name=heading)).to_be_visible(timeout=60_000)