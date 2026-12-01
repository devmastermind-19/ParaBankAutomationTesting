@login
Feature: Login

  Scenario Outline: User logs in using the provided dataset
    Given the user navigates to the ParaBank Login page
    When the user enters the username for "<tc_id>"
    And the user enters the password for "<tc_id>"
    And the user clicks the Login button
    Then the login result should match the expected result for "<tc_id>"

    Examples:
      | tc_id     | iteration |
      | TC_02_001 | DV_1      |
      | TC_02_003 | DV_2      |
