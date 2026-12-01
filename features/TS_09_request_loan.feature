@request_loan
Feature: Request Loan

  Scenario Outline: User submits a loan request using the provided dataset
    Given the user is signed in to ParaBank
    When the user opens the Request Loan page
    And the user submits the loan request using the dataset for "<tc_id>"
    Then the loan request result should match the expected result for "<tc_id>"

    Examples:
      | tc_id     | iteration |
      | TC_09_001 | DV_1      |
      | TC_09_002 | DV_2      |
      | TC_09_003 | DV_3      |
      | TC_09_004 | DV_4      |
      | TC_09_005 | DV_5      |
      | TC_09_006 | DV_6      |
