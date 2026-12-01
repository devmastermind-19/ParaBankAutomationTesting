@update_contact_info
Feature: Update Contact Info

  Scenario Outline: User updates contact information using the provided dataset
    Given the user is signed in to ParaBank
    When the user opens the Update Contact Info page
    And the user updates the contact information using the dataset for "<tc_id>"
    Then the contact info result should match the expected result for "<tc_id>"

    Examples:
      | tc_id     | iteration |
      | TC_08_001 | DV_1      |
      | TC_08_002 | DV_2      |
      | TC_08_003 | DV_3      |
      | TC_08_004 | DV_4      |
      | TC_08_005 | DV_5      |
      | TC_08_006 | DV_6      |
