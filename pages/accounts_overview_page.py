"""
accounts_overview_page.py - Accounts Overview Page Object
=========================================================

This class represents the ParaBank Accounts Overview page using the
Page Object Model (POM) design pattern.

It provides reusable methods to:
- navigate from the left-hand Account Services menu to Accounts Overview
- verify the page loaded successfully
- inspect account table rows and values
- convert the displayed balance into a numeric value
"""

from pages.base_page import BasePage


class AccountsOverviewPage(BasePage):
    """Page object for the ParaBank Accounts Overview workflow."""

    ACCOUNTS_OVERVIEW_LINK = "a:has-text('Accounts Overview')"
    OVERVIEW_HEADING = "#overviewAccountsApp h1.title:has-text('Accounts Overview')"
    ACCOUNT_TABLE = "#accountTable"
    ACCOUNT_ROWS = "#accountTable tbody tr:not(:has-text('Total'))"
    ACCOUNT_NUMBER_LINK = "td:nth-child(1) a"
    BALANCE_CELL = "td:nth-child(2)"

    def open(self):
        """Navigate to the Accounts Overview page from the left menu."""
        self.click_element(self.ACCOUNTS_OVERVIEW_LINK)
        self.wait_for_element(self.OVERVIEW_HEADING, timeout=10000)
        self.wait_for_element(self.ACCOUNT_TABLE, timeout=10000)

    def is_overview_displayed(self):
        """Return True when the Accounts Overview heading is visible."""
        return self.is_element_visible(self.OVERVIEW_HEADING, timeout=10000)

    def get_account_rows(self):
        """Return locators for actual account rows, excluding the totals row."""
        return self.page.locator(self.ACCOUNT_ROWS)

    def get_account_count(self):
        """Return the number of actual account rows shown on the page."""
        try:
            self.page.locator(self.ACCOUNT_ROWS).first.wait_for(
                state="visible", timeout=10000
            )
        except Exception:
            pass
        return self.page.locator(self.ACCOUNT_ROWS).count()

    def get_account_row(self, index=0):
        """Return the locator for a specific account row by index."""
        return self.get_account_rows().nth(index)

    def get_account_number(self, index=0):
        """Return the account number text for a given row."""
        row = self.get_account_row(index)
        return row.locator(self.ACCOUNT_NUMBER_LINK).text_content().strip()

    def get_account_balance(self, index=0):
        """Return the balance text for a given row."""
        row = self.get_account_row(index)
        return row.locator(self.BALANCE_CELL).text_content().strip()

    def parse_balance(self, balance_text):
        """Convert a displayed balance string like '$5,022.93' into a float."""
        normalized = balance_text.replace(',', '').replace('$', '').strip()
        try:
            return float(normalized)
        except ValueError:
            raise AssertionError(f"Balance value is not numeric: '{balance_text}'")
