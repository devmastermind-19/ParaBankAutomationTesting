@registration
Feature: Registration

  Scenario Outline: User registers with the provided dataset
    Given the user navigates to the ParaBank Registration page
    When the user submits the registration form for "<tc_id>"
    Then the registration outcome should match the expected result for "<tc_id>"

    Examples:
      | tc_id     | iteration |
      | TC_01_001 | DV_1      |
      | TC_01_002 | DV_2      |
      | TC_01_003 | DV_3      |
      | TC_01_004 | DV_4      |
      | TC_01_005 | DV_5      |
