@open_new_account
Feature: Open New Account

  Scenario Outline: User creates a new account using the provided dataset
    Given the user is signed in to ParaBank
    When the user opens the Open New Account page
    And the user creates the account using the dataset for "<tc_id>"
    Then the new account result should match the expected result for "<tc_id>"

    Examples:
      | tc_id     | iteration |
      | TC_03_001 | DV_1      |
      | TC_03_002 | DV_2      |
