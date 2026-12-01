@fund_transfer
Feature: Fund Transfer

  Scenario Outline: User transfers funds using the provided dataset
    Given the user is signed in to ParaBank
    When the user opens the Transfer Funds page
    And the user transfers funds using the dataset for "<tc_id>"
    Then the transfer result should match the expected result for "<tc_id>"

    Examples:
      | tc_id     | iteration |
      | TC_05_001 | DV_1      |
      | TC_05_002 | DV_2      |
      | TC_05_003 | DV_3      |
      | TC_05_004 | DV_4      |
      | TC_05_005 | DV_5      |
