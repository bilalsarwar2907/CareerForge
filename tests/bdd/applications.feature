Feature: Applications are private
  Each user sees only their own job applications.

  Scenario: A user sees only their own applications
    Given user "anna" has saved an application to "Netcompany"
    And user "bo" is logged in
    When bo asks for his applications
    Then he does not see "Netcompany"

  Scenario: No token, no data
    Given no user is logged in
    When someone asks for applications
    Then the answer is 401