@customer_care
Feature: Customer Care

  Scenario Outline: User submits a customer care request using the provided dataset
    Given the user is signed in to ParaBank
    When the user opens the Customer Care page
    And the user submits the customer care request using the dataset for "<tc_id>"
    Then the customer care result should match the expected result for "<tc_id>"

    Examples:
      | tc_id     | iteration |
      | TC_11_001 | DV_1      |
      | TC_11_002 | DV_2      |
      | TC_11_003 | DV_3      |
      | TC_11_004 | DV_4      |
      | TC_11_005 | DV_5      |
      | TC_11_006 | DV_6      |
      | TC_11_007 | DV_7      |
