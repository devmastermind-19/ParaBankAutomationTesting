"""
bill_pay_page.py - Bill Pay Page Object
======================================

This class represents the ParaBank Bill Pay workflow using the
Page Object Model (POM) design pattern.
"""

from pages.base_page import BasePage


class BillPayPage(BasePage):
    """Page object for the ParaBank Bill Pay workflow."""

    BILL_PAY_LINK = "a:has-text('Bill Pay')"

    PAYEE_NAME_INPUT = "input[name='payee.name']"
    ADDRESS_INPUT = "input[name='payee.address.street']"
    CITY_INPUT = "input[name='payee.address.city']"
    STATE_INPUT = "input[name='payee.address.state']"
    ZIP_CODE_INPUT = "input[name='payee.address.zipCode']"
    PHONE_INPUT = "input[name='payee.phoneNumber']"
    ACCOUNT_NUMBER_INPUT = "input[name='payee.accountNumber']"
    VERIFY_ACCOUNT_INPUT = "input[name='verifyAccount']"
    AMOUNT_INPUT = "input[name='amount']"
    FROM_ACCOUNT_SELECT = "select[name='fromAccountId']"
    SEND_PAYMENT_BUTTON = "input[value='Send Payment']"

    PAGE_HEADING = "h1.title:has-text('Bill Payment Service')"
    SUCCESS_HEADING = "h1.title:has-text('Bill Payment Complete')"
    SUCCESS_CONTAINER = "#billpayResult"
    ERROR_CONTAINER = "#billpayError"

    VALIDATION_MESSAGES = {
        "name": "#validationModel-name",
        "address": "#validationModel-address",
        "city": "#validationModel-city",
        "state": "#validationModel-state",
        "zipCode": "#validationModel-zipCode",
        "phoneNumber": "#validationModel-phoneNumber",
        "account_empty": "#validationModel-account-empty",
        "account_invalid": "#validationModel-account-invalid",
        "verifyAccount_empty": "#validationModel-verifyAccount-empty",
        "verifyAccount_invalid": "#validationModel-verifyAccount-invalid",
        "verifyAccount_mismatch": "#validationModel-verifyAccount-mismatch",
        "amount_empty": "#validationModel-amount-empty",
        "amount_invalid": "#validationModel-amount-invalid",
    }

    def open(self):
        """Navigate to the Bill Pay form from the left-side menu."""
        self.click_element(self.BILL_PAY_LINK)
        self.wait_for_element(self.PAYEE_NAME_INPUT, timeout=10000)
        self.wait_for_element(self.FROM_ACCOUNT_SELECT, timeout=10000)

    def wait_for_accounts_loaded(self):
        """Wait until the From Account dropdown has at least one option."""
        self.page.wait_for_function(
            "selector => document.querySelectorAll(selector).length > 0",
            arg=f"{self.FROM_ACCOUNT_SELECT} option",
            timeout=10000,
        )

    def fill_form(self, data):
        """Fill all Bill Pay form fields from a data dictionary."""
        self.fill_field(self.PAYEE_NAME_INPUT, str(data.get("payee_name", "")))
        self.fill_field(self.ADDRESS_INPUT, str(data.get("address", "")))
        self.fill_field(self.CITY_INPUT, str(data.get("city", "")))
        self.fill_field(self.STATE_INPUT, str(data.get("state", "")))
        self.fill_field(self.ZIP_CODE_INPUT, str(data.get("zip_code", "")))
        self.fill_field(self.PHONE_INPUT, str(data.get("phone_number", "")))
        self.fill_field(self.ACCOUNT_NUMBER_INPUT, str(data.get("account_number", "")))
        self.fill_field(self.VERIFY_ACCOUNT_INPUT, str(data.get("verify_account_number", "")))
        self.fill_field(self.AMOUNT_INPUT, str(data.get("amount", "")))

    def select_from_account(self, account_id):
        """Select the source account using its account number value."""
        self.page.select_option(self.FROM_ACCOUNT_SELECT, value=str(account_id))

    def click_send_payment(self):
        """Submit the Bill Pay form."""
        self.click_element(self.SEND_PAYMENT_BUTTON)

    def is_bill_pay_page_displayed(self):
        """Return True when the Bill Pay form heading is visible."""
        return self.is_element_visible(self.PAGE_HEADING, timeout=10000)

    def is_payment_successful(self, timeout=10000):
        """Return True when the Bill Payment Complete heading is visible."""
        return self.is_element_visible(self.SUCCESS_HEADING, timeout=timeout)

    def get_success_message(self):
        """Return the Bill Payment Complete result text."""
        return self.get_text(self.SUCCESS_CONTAINER)

    def get_validation_errors(self):
        """Collect visible validation errors mapped to the field names used by the form."""
        errors = {}
        for key, locator in self.VALIDATION_MESSAGES.items():
            if self.is_element_visible(locator, timeout=500):
                errors[key] = self.get_text(locator)
        return errors

    def get_error_for_field(self, field_name):
        """Return a validation error text for a specific field name if visible."""
        locator = self.VALIDATION_MESSAGES.get(field_name)
        if locator and self.is_element_visible(locator, timeout=500):
            return self.get_text(locator)
        return ""

    def is_error_visible(self):
        """Return True if the generic Bill Pay error block is visible."""
        return self.is_element_visible(self.ERROR_CONTAINER, timeout=3000)
