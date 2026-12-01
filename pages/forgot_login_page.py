"""
forgot_login_page.py - Forgot Login Info Page Object
====================================================

This class represents the ParaBank "Forgot login info?" customer lookup
workflow using the Page Object Model (POM) design pattern.

PAGE URL: https://parabank.parasoft.com/parabank/lookup.htm
"""

from pages.base_page import BasePage
from utilities.config import Config


class ForgotLoginPage(BasePage):
    """Page object for the ParaBank Customer Lookup workflow."""

    URL = f"{Config.BASE_URL}/lookup.htm"

    PAGE_HEADING = "h1.title:has-text('Customer Lookup')"
    FIRST_NAME_INPUT = "#firstName"
    LAST_NAME_INPUT = "#lastName"
    ADDRESS_INPUT = "#address\\.street"
    CITY_INPUT = "#address\\.city"
    STATE_INPUT = "#address\\.state"
    ZIP_CODE_INPUT = "#address\\.zipCode"
    SSN_INPUT = "#ssn"
    FIND_LOGIN_INFO_BUTTON = "input[value='Find My Login Info']"
    RIGHT_PANEL = "#rightPanel"
    ERROR_HEADING = "#rightPanel h1.title:has-text('Error!')"
    ERROR_MESSAGE = "#rightPanel p"

    def open(self):
        """Navigate to the Customer Lookup page and wait for the form to render."""
        self.navigate_to(self.URL)
        self.wait_for_element(self.PAGE_HEADING, timeout=10000)

    def fill_lookup_form(self, data):
        """Fill the customer lookup form using a dictionary of values."""
        self.wait_for_element(self.FIRST_NAME_INPUT, timeout=5000)
        self.fill_field(self.FIRST_NAME_INPUT, data["first_name"])
        self.fill_field(self.LAST_NAME_INPUT, data["last_name"])
        self.fill_field(self.ADDRESS_INPUT, data["address"])
        self.fill_field(self.CITY_INPUT, data["city"])
        self.fill_field(self.STATE_INPUT, data["state"])
        self.fill_field(self.ZIP_CODE_INPUT, data["zip_code"])
        self.fill_field(self.SSN_INPUT, data["ssn"])

    def click_find_my_login_info(self):
        """Submit the lookup request."""
        self.click_element(self.FIND_LOGIN_INFO_BUTTON)

    def get_result_text(self):
        """Return the full text content of the right panel after submission."""
        return self.get_text(self.RIGHT_PANEL)

    def is_result_displayed(self):
        """Return True when the lookup response area is visible."""
        return self.is_element_visible(self.RIGHT_PANEL, timeout=10000)

    def is_error_visible(self):
        """Return True if the lookup flow shows an error page/result."""
        return self.is_element_visible(self.ERROR_HEADING, timeout=5000)

    def get_error_message(self):
        """Return the error message text if the lookup response is an error."""
        if self.is_error_visible():
            return self.get_text(self.ERROR_MESSAGE)
        return ""

    def get_validation_errors(self):
        """Read validation messages from the lookup form response area."""
        errors = {}
        panel_text = self.get_result_text()

        validation_map = {
            "first_name": "First name is required.",
            "last_name": "Last name is required.",
            "address": "Address is required.",
            "city": "City is required.",
            "state": "State is required.",
            "zip_code": "Zip Code is required.",
            "ssn": "Social Security Number is required.",
        }

        for field_name, message in validation_map.items():
            if message in panel_text:
                errors[field_name] = message

        return errors
