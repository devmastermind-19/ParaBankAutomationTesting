@accounts_overview
Feature: Accounts Overview

  Scenario Outline: User views the account overview with the provided dataset
    Given the user is signed in to ParaBank
    When the user opens the Accounts Overview page
    Then the accounts overview result should match the expected result for "<tc_id>"

    Examples:
      | tc_id     | iteration |
      | TC_04_001 | DV_1      |
