"""
find_transactions_page.py - Find Transactions Page Object
=========================================================

This class represents the ParaBank "Find Transactions" workflow using the
Page Object Model (POM) pattern.
"""

from pages.base_page import BasePage


class FindTransactionsPage(BasePage):
    """Page object for the ParaBank Find Transactions workflow."""

    FIND_TRANSACTIONS_LINK = "a:has-text('Find Transactions')"

    PAGE_HEADING = "h1.title:has-text('Find Transactions')"
    ACCOUNT_SELECT = "select#accountId"
    TRANSACTION_ID_INPUT = "input#transactionId"
    TRANSACTION_DATE_INPUT = "input#transactionDate"
    FROM_DATE_INPUT = "input#fromDate"
    TO_DATE_INPUT = "input#toDate"
    AMOUNT_INPUT = "input#amount"

    FIND_BY_ID_BUTTON = "button#findById"
    FIND_BY_DATE_BUTTON = "button#findByDate"
    FIND_BY_DATE_RANGE_BUTTON = "button#findByDateRange"
    FIND_BY_AMOUNT_BUTTON = "button#findByAmount"

    RESULT_TABLE = "#transactionTable"
    RESULT_BODY = "#transactionBody"
    RESULT_CONTAINER = "#resultContainer"
    ERROR_CONTAINER = "#errorContainer"
    ERROR_BLOCK = "#errorContainer .error"
    TRANSACTION_ID_ERROR = "#transactionIdError"

    def open(self):
        """Open the Find Transactions page from the left navigation."""
        self.click_element(self.FIND_TRANSACTIONS_LINK)
        self.wait_for_element(self.ACCOUNT_SELECT, timeout=10000)
        self.wait_for_element(self.FIND_BY_ID_BUTTON, timeout=10000)
        self.wait_for_element(self.FIND_BY_DATE_BUTTON, timeout=10000)
        self.wait_for_element(self.FIND_BY_DATE_RANGE_BUTTON, timeout=10000)
        self.wait_for_element(self.FIND_BY_AMOUNT_BUTTON, timeout=10000)

    def wait_for_accounts_loaded(self):
        """Wait until the account dropdown has at least one option."""
        try:
            self.page.wait_for_function(
                "selector => document.querySelectorAll(selector).length > 0",
                arg=f"{self.ACCOUNT_SELECT} option",
                timeout=5000,
            )
        except Exception:
            pass
        return self.page.locator(f"{self.ACCOUNT_SELECT} option").count()

    def wait_for_search_result(self):
        """Wait for the search response container to render after a form submission."""
        try:
            self.page.wait_for_selector(self.RESULT_CONTAINER, state="visible", timeout=3000)
            return
        except Exception:
            pass

        self.page.wait_for_selector(self.ERROR_CONTAINER, state="visible", timeout=3000)

    def select_account(self, account_id):
        """Select a specific account from the dropdown."""
        self.page.select_option(self.ACCOUNT_SELECT, value=str(account_id))
        return self.page.locator(self.ACCOUNT_SELECT).input_value()

    def search_by_transaction_id(self, transaction_id):
        """Search a transaction by transaction ID."""
        self.fill_field(self.TRANSACTION_ID_INPUT, str(transaction_id))
        self.click_element(self.FIND_BY_ID_BUTTON)
        self.wait_for_search_result()

    def search_by_transaction_date(self, transaction_date):
        """Search a transaction by transaction date."""
        self.fill_field(self.TRANSACTION_DATE_INPUT, str(transaction_date))
        self.click_element(self.FIND_BY_DATE_BUTTON)
        self.wait_for_search_result()

    def search_by_date_range(self, from_date, to_date):
        """Search transactions using a date range."""
        self.fill_field(self.FROM_DATE_INPUT, str(from_date))
        self.fill_field(self.TO_DATE_INPUT, str(to_date))
        self.click_element(self.FIND_BY_DATE_RANGE_BUTTON)
        self.wait_for_search_result()

    def search_by_amount(self, amount):
        """Search transactions by amount."""
        self.fill_field(self.AMOUNT_INPUT, str(amount))
        self.click_element(self.FIND_BY_AMOUNT_BUTTON)
        self.wait_for_search_result()

    def submit_empty_id_search(self):
        """Submit Find by Transaction ID with no input and wait for validation."""
        self.click_element(self.FIND_BY_ID_BUTTON)
        self.page.wait_for_selector(self.TRANSACTION_ID_ERROR, state="visible", timeout=3000)

    def submit_empty_search_expecting_error(self):
        """Submit Find by Transaction ID and wait for the error container."""
        self.click_element(self.FIND_BY_ID_BUTTON)
        self.page.wait_for_selector(self.ERROR_CONTAINER, state="visible", timeout=3000)

    def is_find_transactions_page_displayed(self):
        """Return True when the page heading is visible."""
        return self.is_element_visible(self.PAGE_HEADING, timeout=10000)

    def get_result_rows(self):
        """Return the visible transaction row count in the result table."""
        try:
            self.page.wait_for_function(
                "selector => document.querySelectorAll(selector).length >= 0",
                arg=f"{self.RESULT_BODY} tr",
                timeout=5000,
            )
        except Exception:
            pass
        return self.page.locator(f"{self.RESULT_BODY} tr").count()

    def get_result_table_text(self):
        """Return the visible text of the transaction results area."""
        if self.is_element_visible(self.RESULT_CONTAINER, timeout=3000):
            return self.page.locator(self.RESULT_TABLE).inner_text()
        return ""

    def get_error_text(self):
        """Return the text shown in the Find Transactions error block, if any."""
        if self.is_element_visible(self.ERROR_CONTAINER, timeout=3000):
            return self.get_text(self.ERROR_BLOCK)
        return ""

    def has_error_block(self):
        """Return True if the Find Transactions error area is visible."""
        return self.is_element_visible(self.ERROR_CONTAINER, timeout=3000)

    def is_result_container_visible(self):
        """Return True when the transaction results container is shown."""
        return self.is_element_visible(self.RESULT_CONTAINER, timeout=5000)

    def is_error_container_visible(self):
        """Return True when the Find Transactions error container is shown."""
        return self.is_element_visible(self.ERROR_CONTAINER, timeout=5000)
