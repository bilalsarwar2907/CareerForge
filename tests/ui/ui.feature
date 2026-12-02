Feature: The CareerForge web page works in a real browser

  Scenario: The start page shows all tabs
    Given the CareerForge app is open
    Then I see the title "CareerForge"
    And I see the tabs "CV Analysis, Job Match, Job Search, Applications, Career Assistant"

  Scenario: The Job Match tab opens
    Given the CareerForge app is open
    When I click the tab "Job Match"
    Then I see the heading "Match CV to Job Description"