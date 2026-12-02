"""BDD tests: applications are private. Scenarios are in applications.feature."""
from fastapi.testclient import TestClient
from pytest_bdd import scenarios, given, when, then, parsers

from careerforge.api.main import app

scenarios("applications.feature")

client = TestClient(app)


def login(username):
    """Register the user (if new), log in, and return the auth header."""
    client.post("/auth/register", json={"username": username, "password": "pass12345"})
    response = client.post("/auth/login", json={"username": username, "password": "pass12345"})
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


@given(parsers.parse('user "{name}" has saved an application to "{company}"'))
def saved_application(name, company):
    client.post(
        "/applications",
        json={"company": company, "role": "Tester", "status": "applied"},
        headers=login(name),
    )


@given("no user is logged in", target_fixture="headers")
def no_user():
    return {}


@when(parsers.parse('"{user}" asks for their applications'), target_fixture="response")
def user_asks(user):
    return client.get("/applications", headers=login(user))


@when("someone asks for applications", target_fixture="response")
def someone_asks(headers):
    return client.get("/applications", headers=headers)


@then(parsers.parse('they do not see "{company}"'))
def does_not_see(response, company):
    assert response.status_code == 200
    companies = [a["company"] for a in response.json()]
    assert company not in companies


@then(parsers.parse('they see "{company}"'))
def does_see(response, company):
    assert response.status_code == 200
    companies = [a["company"] for a in response.json()]
    assert company in companies


@then("the answer is 401")
def answer_is_401(response):
    assert response.status_code == 401

@when(parsers.parse('someone saves an application to "{company}"'), target_fixture="response")
def someone_saves(headers, company):
    return client.post(
        "/applications",
        json={"company": company, "role": "Tester", "status": "applied"},
        headers=headers,
    )


@when(parsers.parse('"{user}" saves an application to "{company}"'), target_fixture="response")
def user_saves(user, company):
    return client.post(
        "/applications",
        json={"company": company, "role": "Tester", "status": "applied"},
        headers=login(user),
    )


@then("the list is empty")
def list_is_empty(response):
    assert response.status_code == 200
    assert response.json() == []


@then(parsers.parse("their total is {count:d}"))
def total_is(response, count):
    assert response.status_code == 200
    assert response.json()["total_applications"] == count    