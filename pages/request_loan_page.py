"""
request_loan_page.py - Request Loan Page Object
================================================

This class represents the ParaBank "Request Loan" workflow using the
Page Object Model (POM) design pattern.

PAGE URL: https://parabank.parasoft.com/parabank/requestloan.htm
(Reached by clicking 'Request Loan' in the left-side Account Services menu)

FORM ELEMENTS (inspected from live ParaBank DOM):
--------------------------------------------------
Field             | Locator                        | Type
------------------|--------------------------------|----------
Loan Amount       | input#amount                   | text
Down Payment      | input#downPayment              | text
From Account      | select#fromAccountId           | dropdown
Apply Button      | input[value='Apply Now']       | submit

RESULT ELEMENTS:
----------------
Element                   | Locator
--------------------------|-------------------------------------------
Approval heading          | #requestLoanResult h1.title (text "Loan Request Processed")
Approved status label     | #loanStatus (text "Approved")
Denied status label       | #loanStatus (text "Denied")
Error / denial message    | #requestLoanError p  OR  .error
"""

from pages.base_page import BasePage


class RequestLoanPage(BasePage):
    """Page object for the ParaBank Request Loan workflow."""

    # -----------------------------------------------------------------
    # Navigation link (in the left Account Services sidebar)
    # -----------------------------------------------------------------
    REQUEST_LOAN_LINK = "a:has-text('Request Loan')"

    # -----------------------------------------------------------------
    # Form input locators
    # -----------------------------------------------------------------
    LOAN_AMOUNT_INPUT  = "input#amount"
    DOWN_PAYMENT_INPUT = "input#downPayment"
    FROM_ACCOUNT_SELECT = "select#fromAccountId"
    APPLY_NOW_BUTTON   = "input[value='Apply Now']"

    # -----------------------------------------------------------------
    # Result / outcome locators
    # -----------------------------------------------------------------
    RESULT_HEADING    = "#requestLoanResult h1.title"   # "Loan Request Processed"
    LOAN_STATUS       = "#loanStatus"                    # "Approved" | "Denied"
    ERROR_CONTAINER   = "#rightPanel"
    ERROR_MESSAGE     = "#rightPanel p.error"

    # -----------------------------------------------------------------
    # Page-level heading (visible as soon as the form loads)
    # -----------------------------------------------------------------
    PAGE_HEADING = "h1.title:has-text('Apply for a Loan')"

    # -----------------------------------------------------------------
    # Navigation
    # -----------------------------------------------------------------
    def open(self):
        """
        Click 'Request Loan' in the left sidebar and wait for the form
        to be fully interactive before returning.
        """
        self.click_element(self.REQUEST_LOAN_LINK)
        self.wait_for_element(self.PAGE_HEADING, timeout=3000)
        self.wait_for_element(self.LOAN_AMOUNT_INPUT, timeout=3000)
        self.wait_for_element(self.FROM_ACCOUNT_SELECT, timeout=3000)

    # -----------------------------------------------------------------
    # Form interactions
    # -----------------------------------------------------------------
    def wait_for_accounts_loaded(self):
        """Wait until the From Account dropdown is populated with at least one option."""
        self.page.wait_for_function(
            "selector => document.querySelectorAll(selector).length > 0",
            arg=f"{self.FROM_ACCOUNT_SELECT} option",
            timeout=3000,
        )

    def enter_loan_amount(self, amount):
        """
        Clear the Loan Amount field and enter the given value.

        Args:
            amount (str | int | float): Value to enter (can be empty string "").
        """
        self.page.locator(self.LOAN_AMOUNT_INPUT).clear()
        if str(amount) != "":
            self.fill_field(self.LOAN_AMOUNT_INPUT, str(amount))

    def enter_down_payment(self, amount):
        """
        Clear the Down Payment field and enter the given value.

        Args:
            amount (str | int | float): Value to enter (can be empty string "").
        """
        self.page.locator(self.DOWN_PAYMENT_INPUT).clear()
        if str(amount) != "":
            self.fill_field(self.DOWN_PAYMENT_INPUT, str(amount))

    def select_from_account(self, index=0):
        """
        Select a source account from the dropdown by its position (0-based index).

        Args:
            index (int): 0 selects the first available account.
        """
        options = self.page.locator(f"{self.FROM_ACCOUNT_SELECT} option").all()
        if options:
            value = options[index].get_attribute("value")
            if value:
                self.page.select_option(self.FROM_ACCOUNT_SELECT, value=value)

    def click_apply_now(self):
        """Submit the Request Loan form by clicking 'Apply Now'."""
        self.click_element(self.APPLY_NOW_BUTTON)

    # -----------------------------------------------------------------
    # Result inspection
    # -----------------------------------------------------------------
    def is_result_displayed(self):
        """Return True when the 'Loan Request Processed' result heading is visible."""
        return self.is_element_visible(self.RESULT_HEADING, timeout=2000)

    def get_loan_status(self):
        """
        Return the loan decision text (e.g. 'Approved' or 'Denied').
        Returns an empty string if the status element is not visible.
        """
        try:
            self.page.locator(self.LOAN_STATUS).wait_for(state="visible", timeout=1500)
            return self.get_text(self.LOAN_STATUS).strip()
        except Exception:
            return ""

    def is_loan_approved(self):
        """Return True when the application returns an 'Approved' status."""
        return "Approved" in self.get_loan_status()

    def is_loan_denied(self):
        """Return True when the application returns a 'Denied' status."""
        return "Denied" in self.get_loan_status()

    def is_error_visible(self):
        """Return True if the error title or message is visible."""
        return self.is_element_visible("#rightPanel h1.title:has-text('Error!')", timeout=1500) or self.is_element_visible(self.ERROR_MESSAGE, timeout=1500)

    def get_error_message(self):
        """Return the error / denial reason text if visible, else empty string."""
        try:
            self.page.locator(self.ERROR_MESSAGE).wait_for(state="visible", timeout=1500)
            return self.get_text(self.ERROR_MESSAGE)
        except Exception:
            return ""

    # -----------------------------------------------------------------
    # Validation helpers
    # -----------------------------------------------------------------
    def is_page_displayed(self):
        """Return True when the Request Loan form heading is visible."""
        return self.is_element_visible(self.PAGE_HEADING, timeout=2000)

    def get_current_url(self):
        """Return the current browser URL."""
        return self.page.url
