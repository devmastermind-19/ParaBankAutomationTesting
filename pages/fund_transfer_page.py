"""
fund_transfer_page.py - Fund Transfer Page Object
===================================================

This class represents the ParaBank "Transfer Funds" page using the
Page Object Model (POM) design pattern.

It provides reusable methods to:
- navigate from the menu to Transfer Funds page
- select From Account and To Account
- input the transfer amount
- submit the transfer
- verify transfer completion and retrieve status messages
"""

from pages.base_page import BasePage


class FundTransferPage(BasePage):
    """Page object for the ParaBank Fund Transfer workflow."""

    TRANSFER_FUNDS_LINK = "a:has-text('Transfer Funds')"
    
    # Form fields locators
    AMOUNT_INPUT = "input#amount"
    FROM_ACCOUNT_SELECT = "select#fromAccountId"
    TO_ACCOUNT_SELECT = "select#toAccountId"
    TRANSFER_BUTTON = "input[type='submit'].button"

    # Post-transfer success locators
    SUCCESS_HEADING = "h1.title:has-text('Transfer Complete!')"
    SUCCESS_MESSAGE = "div#showResult p:first-of-type"

    def open(self):
        """Navigate to the Transfer Funds form."""
        self.click_element(self.TRANSFER_FUNDS_LINK)
        self.wait_for_element(self.AMOUNT_INPUT, timeout=10000)
        self.wait_for_element(self.FROM_ACCOUNT_SELECT, timeout=10000)
        self.wait_for_element(self.TO_ACCOUNT_SELECT, timeout=10000)

    def wait_for_accounts_loaded(self):
        """Wait for both account dropdowns to populate with at least one option."""
        self.page.wait_for_function(
            "selector => document.querySelectorAll(selector).length > 0",
            arg=f"{self.FROM_ACCOUNT_SELECT} option",
            timeout=10000,
        )
        self.page.wait_for_function(
            "selector => document.querySelectorAll(selector).length > 0",
            arg=f"{self.TO_ACCOUNT_SELECT} option",
            timeout=10000,
        )

    def enter_amount(self, amount):
        """Type the transfer amount into the input field."""
        self.fill_field(self.AMOUNT_INPUT, str(amount))

    def select_from_account(self, account_id):
        """Select the From Account by its value (account number string)."""
        self.page.select_option(self.FROM_ACCOUNT_SELECT, value=str(account_id))

    def select_to_account(self, account_id):
        """Select the To Account by its value (account number string)."""
        self.page.select_option(self.TO_ACCOUNT_SELECT, value=str(account_id))

    def click_transfer(self):
        """Click the Transfer submit button."""
        self.click_element(self.TRANSFER_BUTTON)

    def is_transfer_successful(self, timeout=10000):
        """Return True if the "Transfer Complete!" heading is visible."""
        return self.is_element_visible(self.SUCCESS_HEADING, timeout=timeout)

    def get_success_message(self):
        """Retrieve the success confirmation text."""
        return self.get_text(self.SUCCESS_MESSAGE)
