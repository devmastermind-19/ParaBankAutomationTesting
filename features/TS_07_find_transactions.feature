@find_transactions
Feature: Find Transactions

  Scenario Outline: User searches for transactions using the provided dataset
    Given the user is signed in to ParaBank
    When the user opens the Find Transactions page
    And the user searches for transactions using the dataset for "<tc_id>"
    Then the transaction result should match the expected result for "<tc_id>"

    Examples:
      | tc_id     | iteration |
      | TC_07_001 | DV_1      |
      | TC_07_002 | DV_2      |
      | TC_07_003 | DV_3      |
      | TC_07_004 | DV_4      |
      | TC_07_005 | DV_5      |
      | TC_07_006 | DV_6      |
