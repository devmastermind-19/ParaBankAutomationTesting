@bill_pay
Feature: Bill Pay

  Scenario Outline: User submits a bill payment using the provided dataset
    Given the user is signed in to ParaBank
    When the user opens the Bill Pay page
    And the user submits the bill payment using the dataset for "<tc_id>"
    Then the bill payment result should match the expected result for "<tc_id>"

    Examples:
      | tc_id     | iteration |
      | TC_06_001 | DV_1      |
      | TC_06_002 | DV_2      |
      | TC_06_003 | DV_3      |
      | TC_06_004 | DV_4      |
