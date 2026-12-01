@forgot_login_info
Feature: Forgot Login Info

  Scenario Outline: User looks up login information using the provided dataset
    Given the user navigates to the ParaBank Forgot Login Info page
    When the user looks up the login information using the dataset for "<tc_id>"
    Then the forgot login info result should match the expected result for "<tc_id>"

    Examples:
      | tc_id     | iteration |
      | TC_10_001 | DV_1      |
      | TC_10_002 | DV_2      |
      | TC_10_003 | DV_3      |
