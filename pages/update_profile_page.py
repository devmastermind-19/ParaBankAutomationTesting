"""
update_profile_page.py - Update Profile Page Object
===================================================

This class represents the ParaBank "Update Contact Info" workflow using
the Page Object Model (POM) design pattern.
"""

from pages.base_page import BasePage


class UpdateProfilePage(BasePage):
    """Page object for the ParaBank Update Profile workflow."""

    UPDATE_CONTACT_INFO_LINK = "a:has-text('Update Contact Info')"

    FIRST_NAME_INPUT = "#customer\\.firstName"
    LAST_NAME_INPUT = "#customer\\.lastName"
    ADDRESS_INPUT = "#customer\\.address\\.street"
    CITY_INPUT = "#customer\\.address\\.city"
    STATE_INPUT = "#customer\\.address\\.state"
    ZIP_CODE_INPUT = "#customer\\.address\\.zipCode"
    PHONE_INPUT = "#customer\\.phoneNumber"
    UPDATE_PROFILE_BUTTON = "input[type='button'][value='Update Profile']"

    PAGE_HEADING = "#updateProfileForm h1.title:has-text('Update Profile')"
    SUCCESS_HEADING = "#updateProfileResult h1.title:has-text('Profile Updated')"
    SUCCESS_CONTAINER = "#updateProfileResult p"
    ERROR_CONTAINER = "#updateProfileError"

    VALIDATION_MESSAGES = {
        "firstName": "#firstName-error",
        "lastName": "#lastName-error",
        "address": "#street-error",
        "city": "#city-error",
        "state": "#state-error",
        "zipCode": "#zipCode-error",
    }

    def open(self):
        """Open the Update Profile page from the left menu in the shared session."""
        self.click_element(self.UPDATE_CONTACT_INFO_LINK)
        self.wait_for_element(self.PAGE_HEADING, timeout=10000)
        self.wait_for_element(self.FIRST_NAME_INPUT, timeout=10000)
        self.wait_for_element(self.UPDATE_PROFILE_BUTTON, timeout=10000)

    def wait_for_form_loaded(self):
        """Wait for the form fields to be present and populated by Angular before editing."""
        self.wait_for_element(self.FIRST_NAME_INPUT, timeout=10000)
        self.wait_for_element(self.LAST_NAME_INPUT, timeout=10000)
        self.wait_for_element(self.ADDRESS_INPUT, timeout=10000)
        self.wait_for_element(self.CITY_INPUT, timeout=10000)
        self.wait_for_element(self.STATE_INPUT, timeout=10000)
        self.wait_for_element(self.ZIP_CODE_INPUT, timeout=10000)
        self.wait_for_element(self.PHONE_INPUT, timeout=10000)
        try:
            self.page.wait_for_function(
                "() => { const el = document.getElementById('customer.firstName'); return el && el.value.trim().length > 0; }",
                timeout=6000,
            )
        except Exception:
            pass

    def fill_form(self, data):
        """Fill the update profile form with values from a data dictionary."""
        for field in (
            self.FIRST_NAME_INPUT,
            self.LAST_NAME_INPUT,
            self.ADDRESS_INPUT,
            self.CITY_INPUT,
            self.STATE_INPUT,
            self.ZIP_CODE_INPUT,
            self.PHONE_INPUT,
        ):
            self.page.locator(field).clear()

        self.fill_field(self.FIRST_NAME_INPUT, str(data.get("first_name", "")))
        self.fill_field(self.LAST_NAME_INPUT, str(data.get("last_name", "")))
        self.fill_field(self.ADDRESS_INPUT, str(data.get("address", "")))
        self.fill_field(self.CITY_INPUT, str(data.get("city", "")))
        self.fill_field(self.STATE_INPUT, str(data.get("state", "")))
        self.fill_field(self.ZIP_CODE_INPUT, str(data.get("zip_code", "")))
        self.fill_field(self.PHONE_INPUT, str(data.get("phone", "")))

    def click_update_profile(self):
        """Submit the update profile form."""
        self.click_element(self.UPDATE_PROFILE_BUTTON)

    def is_profile_update_successful(self, timeout=10000):
        """Return True if the Profile Updated heading is visible."""
        return self.is_element_visible(self.SUCCESS_HEADING, timeout=timeout)

    def get_success_message(self):
        """Return the success message text shown after a valid update."""
        return self.get_text(self.SUCCESS_CONTAINER)

    def get_validation_errors(self):
        """Collect all visible validation errors for the Update Profile form."""
        errors = {}
        for key, locator in self.VALIDATION_MESSAGES.items():
            if self.is_element_visible(locator, timeout=500):
                errors[key] = self.get_text(locator)
        return errors

    def get_error_for_field(self, field_name):
        """Return the visible validation message for a specific field if present."""
        locator = self.VALIDATION_MESSAGES.get(field_name)
        if locator and self.is_element_visible(locator, timeout=500):
            return self.get_text(locator)
        return ""

    def is_error_visible(self):
        """Return True if the generic profile update error container is visible."""
        return self.is_element_visible(self.ERROR_CONTAINER, timeout=3000)
