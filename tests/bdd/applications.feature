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

  Scenario: Saving without login is refused
    Given no user is logged in
    When someone saves an application to "Netcompany"
    Then the answer is 401

  Scenario: A new user has no applications
    Given user "anna" has saved an application to "Netcompany"
    When "carl" asks for their applications
    Then the list is empty

  Scenario: The saved count only counts your own applications
    Given user "anna" has saved an application to "Netcompany"
    And user "anna" has saved an application to "Coop"
    When "bo" saves an application to "Netcompany"
    Then their total is 1