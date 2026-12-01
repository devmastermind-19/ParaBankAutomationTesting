"""
open_new_account_page.py - Open New Account Page Object
======================================================

This class represents the ParaBank "Open New Account" page using the
Page Object Model (POM) design pattern.

It provides reusable methods to:
- navigate from the Account Overview page to the Open New Account form
- select the account type (SAVINGS or CHECKING)
- choose an existing account to fund the new account
- submit the request
- verify that a new account number was generated successfully
"""

from pages.base_page import BasePage


class OpenNewAccountPage(BasePage):
    """Page object for the ParaBank Open New Account workflow."""

    # Locator for the left-side navigation link to open the new account page.
    OPEN_NEW_ACCOUNT_LINK = "a:has-text('Open New Account')"

    # Form locators for the account type and existing account selectors.
    ACCOUNT_TYPE_SELECT = "select#type"
    FROM_ACCOUNT_SELECT = "select#fromAccountId"
    OPEN_ACCOUNT_BUTTON = "input[value='Open New Account']"

    # Locator for the new account number displayed after the account is created.
    NEW_ACCOUNT_ID = "#newAccountId"

    def open(self):
        """Navigate to the Open New Account form from the Account Overview page."""
        self.click_element(self.OPEN_NEW_ACCOUNT_LINK)
        self.wait_for_element(self.ACCOUNT_TYPE_SELECT, timeout=10000)

    def select_account_type(self, account_type):
        """Select the requested account type from the dropdown."""
        self.page.select_option(self.ACCOUNT_TYPE_SELECT, label=account_type)

    def select_existing_account(self, index=0):
        """Select an available existing account by index (default is first)."""
        # Wait for the account list to populate after selecting the account type.
        self.page.wait_for_function(
            "selector => document.querySelectorAll(selector).length > 0",
            arg=f"{self.FROM_ACCOUNT_SELECT} option",
            timeout=10000,
        )

        options = self.page.locator(f"{self.FROM_ACCOUNT_SELECT} option")
        count = options.count()
        if count == 0:
            raise AssertionError("No existing accounts were available to fund the new account.")

        if index >= count:
            raise AssertionError(
                f"Requested existing account index {index} is out of range. "
                f"Available account count: {count}."
            )

        option = options.nth(index)
        value = option.get_attribute("value")
        if not value:
            value = option.text_content().strip()

        self.page.select_option(self.FROM_ACCOUNT_SELECT, value)

    def click_open_account(self):
        """Submit the Open New Account form."""
        self.click_element(self.OPEN_ACCOUNT_BUTTON)

    def is_account_opened(self):
        """Return True if the new account number is displayed."""
        return self.is_element_visible(self.NEW_ACCOUNT_ID, timeout=10000)

    def get_new_account_number(self):
        """Retrieve the newly created account number from the success page."""
        return self.get_text(self.NEW_ACCOUNT_ID)
