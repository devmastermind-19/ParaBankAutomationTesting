"""
customer_care_page.py - Customer Care Page Object
=================================================

This class represents the ParaBank "Customer Care" contact form
workflow using the Page Object Model (POM) design pattern.

PAGE URL: https://parabank.parasoft.com/parabank/contact.htm
"""

from pages.base_page import BasePage
from utilities.config import Config


class CustomerCarePage(BasePage):
    """Page object for the ParaBank Customer Care workflow."""

    URL = f"{Config.BASE_URL}/contact.htm"

    PAGE_HEADING = "h1.title:has-text('Customer Care')"
    NAME_INPUT = "input[name='name']"
    EMAIL_INPUT = "input[name='email']"
    PHONE_INPUT = "input[name='phone']"
    MESSAGE_TEXTAREA = "textarea[name='message']"
    SEND_BUTTON = "input[value='Send to Customer Care']"
    RESULT_PANEL = "#rightPanel"

    def open(self):
        """Navigate to the Customer Care page and wait for the form to render."""
        self.navigate_to(self.URL)
        self.wait_for_element(self.PAGE_HEADING, timeout=10000)

    def fill_customer_care_form(self, data):
        """Fill the Customer Care form using a dictionary of values."""
        self.wait_for_element(self.NAME_INPUT, timeout=5000)
        self.fill_field(self.NAME_INPUT, data["name"])
        self.fill_field(self.EMAIL_INPUT, data["email"])
        self.fill_field(self.PHONE_INPUT, data["phone"])
        self.fill_field(self.MESSAGE_TEXTAREA, data["message"])

    def click_send_to_customer_care(self):
        """Submit the Customer Care request."""
        self.click_element(self.SEND_BUTTON)

    def get_result_text(self):
        """Return the visible content of the right panel after submission."""
        return self.get_text(self.RESULT_PANEL)

    def is_confirmation_displayed(self):
        """Return True when the success confirmation is visible."""
        result_text = self.get_result_text()
        return "Thank you" in result_text and "Customer Care Representative" in result_text

    def get_validation_errors(self):
        """Read validation messages from the Customer Care form response area."""
        errors = {}
        panel_text = self.get_result_text()

        validation_map = {
            "name": "Name is required.",
            "email": "Email is required.",
            "phone": "Phone is required.",
            "message": "Message is required.",
        }

        for field_name, message in validation_map.items():
            if message in panel_text:
                errors[field_name] = message

        return errors
