Feature: Applications are private
  Each user sees only their own job applications.

  Scenario: A user does not see other users' applications
    Given user "anna" has saved an application to "Netcompany"
    When "bo" asks for their applications
    Then they do not see "Netcompany"

  Scenario: A user sees their own applications
    Given user "anna" has saved an application to "Netcompany"
    When "anna" asks for their applications
    Then they see "Netcompany"

  Scenario: No token, no data
    Given no user is logged in
    When someone asks for applications
    Then the answer is 401