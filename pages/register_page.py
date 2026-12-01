"""
register_page.py - Registration Page Object
=============================================

This class represents the ParaBank Registration page using the
Page Object Model (POM) design pattern.

WHAT IS A PAGE OBJECT?
----------------------
A Page Object is a class that:
1. Stores all the locators (selectors) for elements on a specific page.
2. Provides methods to interact with those elements.
3. Hides the technical details of HOW we interact with the page.

The test file never touches locators directly — it only calls methods
like register_page.fill_registration_form(data).

WHY IS THIS IMPORTANT?
----------------------
If ParaBank changes their HTML (e.g., renames an element ID), we only
update THIS file. All 5 tests continue working without any changes.

PAGE URL: https://parabank.parasoft.com/parabank/register.htm

FORM FIELDS (from actual page inspection):
-------------------------------------------
Field             | Element ID                    | Type
------------------|-------------------------------|----------
First Name        | customer.firstName            | text
Last Name         | customer.lastName             | text
Address           | customer.address.street       | text
City              | customer.address.city         | text
State             | customer.address.state        | text
Zip Code          | customer.address.zipCode      | text
Phone #           | customer.phoneNumber          | text
SSN               | customer.ssn                  | text
Username          | customer.username             | text
Password          | customer.password             | password
Confirm           | repeatedPassword              | password
Register Button   | input[value='Register']       | submit
"""

from pages.base_page import BasePage  # Import our parent class
from utilities.config import Config


class RegisterPage(BasePage):
    """
    RegisterPage contains all locators and methods for the ParaBank
    registration form page.

    It inherits from BasePage, so it can use all the reusable methods
    like fill_field(), click_element(), get_text(), etc.
    """

    # ===================================================================
    # URL - The web address of the registration page
    # ===================================================================
    URL = f"{Config.BASE_URL}/register.htm"

    # ===================================================================
    # LOCATORS - CSS selectors to find each element on the page
    # ===================================================================
    # These use the 'id' attribute from the actual ParaBank HTML.
    # The dots in IDs like "customer.firstName" need to be escaped
    # with backslashes in CSS selectors: "customer\\.firstName"
    # In Python strings, we need double backslashes: "customer\\.firstName"
    #
    # Format: "#id" is a CSS selector that finds an element by its id.
    # ===================================================================

    # --- Form Input Fields ---
    FIRST_NAME_INPUT = "#customer\\.firstName"      # First Name text field
    LAST_NAME_INPUT = "#customer\\.lastName"         # Last Name text field
    ADDRESS_INPUT = "#customer\\.address\\.street"   # Address (Street) text field
    CITY_INPUT = "#customer\\.address\\.city"        # City text field
    STATE_INPUT = "#customer\\.address\\.state"      # State text field
    ZIP_CODE_INPUT = "#customer\\.address\\.zipCode" # Zip Code text field
    PHONE_INPUT = "#customer\\.phoneNumber"          # Phone Number text field
    SSN_INPUT = "#customer\\.ssn"                    # SSN text field
    USERNAME_INPUT = "#customer\\.username"           # Username text field
    PASSWORD_INPUT = "#customer\\.password"           # Password field
    CONFIRM_PASSWORD_INPUT = "#repeatedPassword"     # Confirm Password field

    # --- Register Button ---
    REGISTER_BUTTON = "input[value='Register']"      # The submit button

    # --- Logout Link ---
    LOGOUT_LINK = "a:has-text('Log Out')"             # Left-side account services logout link

    # --- Success Elements (appear after successful registration) ---
    # The h1 tag that shows "Welcome <username>"
    WELCOME_HEADING = "#rightPanel h1.title"
    # The paragraph that shows "Your account was created successfully..."
    # We use a specific locator that only matches the success message text to prevent matching the description text on the registration page.
    SUCCESS_MESSAGE = "#rightPanel p:has-text('Your account was created successfully.')"

    # --- Validation Error Elements ---
    # When required fields are empty, ParaBank shows error messages
    # next to each field. These use <span> elements with class "error".
    # Each error span has an id like "customer.firstName.errors"
    FIRST_NAME_ERROR = "#customer\\.firstName\\.errors"
    LAST_NAME_ERROR = "#customer\\.lastName\\.errors"
    ADDRESS_ERROR = "#customer\\.address\\.street\\.errors"
    CITY_ERROR = "#customer\\.address\\.city\\.errors"
    STATE_ERROR = "#customer\\.address\\.state\\.errors"
    ZIP_CODE_ERROR = "#customer\\.address\\.zipCode\\.errors"
    SSN_ERROR = "#customer\\.ssn\\.errors"
    USERNAME_ERROR = "#customer\\.username\\.errors"
    PASSWORD_ERROR = "#customer\\.password\\.errors"
    CONFIRM_PASSWORD_ERROR = "#repeatedPassword\\.errors"

    # ===================================================================
    # METHODS - Actions we can perform on the registration page
    # ===================================================================

    def open(self):
        """
        Navigate to the ParaBank registration page.

        This calls the parent class's navigate_to() method with the
        registration page URL.
        """
        self.navigate_to(self.URL)

    def fill_registration_form(self, data):
        """
        Fill all fields of the registration form using data from a dictionary.

        Args:
            data (dict): A dictionary containing form field values.
                         Keys must match the JSON test_data keys:
                         {
                             "first_name": "Mubashra",
                             "last_name": "Afzal",
                             "address": "ABC Street",
                             "city": "Toba Tek Singh",
                             "state": "Punjab",
                             "zip_code": "54000",
                             "phone": "03146241486",
                             "ssn": "123456789",
                             "username": "mubashra123",
                             "password": "Pass@123",
                             "confirm_password": "Pass@123"
                         }

        HOW IT WORKS:
        Each fill_field() call:
        1. Finds the input element using the CSS selector (locator).
        2. Clears any existing text in the field.
        3. Types the new value from the data dictionary.
        """
        # 1. Ensure the username input is present (page may render slowly)
        self.scroll_to_element(self.USERNAME_INPUT)
        self.wait_for_element(self.USERNAME_INPUT, timeout=3000)

        # 2. Scroll back up to the top field before filling and ensure visibility
        self.scroll_to_element(self.FIRST_NAME_INPUT)
        self.wait_for_element(self.FIRST_NAME_INPUT, timeout=3000)
        
        # 3. Fill the top section of the form
        self.fill_field(self.FIRST_NAME_INPUT, data["first_name"])
        self.fill_field(self.LAST_NAME_INPUT, data["last_name"])
        self.fill_field(self.ADDRESS_INPUT, data["address"])
        self.fill_field(self.CITY_INPUT, data["city"])
        self.fill_field(self.STATE_INPUT, data["state"])
        self.fill_field(self.ZIP_CODE_INPUT, data["zip_code"])
        
        # 4. Scroll down to make the username/password fields visible before filling
        self.scroll_to_element(self.USERNAME_INPUT)
        self.wait_for_element(self.USERNAME_INPUT, timeout=2000)
        
        # 5. Fill the remaining fields
        self.fill_field(self.PHONE_INPUT, data["phone"])
        self.fill_field(self.SSN_INPUT, data["ssn"])
        self.fill_field(self.USERNAME_INPUT, data["username"])
        self.fill_field(self.PASSWORD_INPUT, data["password"])
        self.fill_field(self.CONFIRM_PASSWORD_INPUT, data["confirm_password"])
        
        # 6. Scroll down to make the Register button visible and ensure it's ready
        self.scroll_to_element(self.REGISTER_BUTTON)
        self.wait_for_element(self.REGISTER_BUTTON, timeout=2000)

    def click_register(self):
        """
        Click the Register button to submit the form.

        After clicking, the page will either:
        - Navigate to a success page (if registration worked)
        - Stay on the same page and show validation errors (if fields are empty)
        """
        self.click_element(self.REGISTER_BUTTON)

    def is_registration_successful(self):
        """
        Check if the registration was successful.

        Returns:
            bool: True if the success message is visible, False otherwise.

        After a successful registration, ParaBank shows:
        - A heading: "Welcome <username>"
        - A message: "Your account was created successfully. You are now logged in."
        """
        # We wait for the heading containing 'Welcome' to appear on the page.
        # This guarantees that the page has transitioned to the success page.
        return self.is_element_visible("h1.title:has-text('Welcome')", timeout=15000)

    def is_welcome_heading_visible(self, timeout=1000):
        """Return True when the post-registration Welcome heading is visible."""
        return self.is_element_visible("h1.title:has-text('Welcome')", timeout=timeout)

    def get_welcome_message(self):
        """
        Get the welcome heading text after successful registration.

        Returns:
            str: The welcome message, e.g., "Welcome mubashra123_1720886542_7381"
        """
        return self.get_text(self.WELCOME_HEADING)

    def get_success_message(self):
        """
        Get the success paragraph text after successful registration.

        Returns:
            str: "Your account was created successfully. You are now logged in."
        """
        return self.get_text(self.SUCCESS_MESSAGE)

    def logout(self):
        """
        Log out from ParaBank using the left-hand Account Services menu.

        This method is intended for use after a successful registration or
        login so the shared browser page can be returned to the Login page
        for the next test without opening a new browser or tab.
        """
        if self.is_element_visible(self.LOGOUT_LINK, timeout=5000):
            self.click_element(self.LOGOUT_LINK)
            # Wait for the login form to appear after logout.
            self.wait_for_element("input[name='username']", timeout=10000)

    def get_validation_errors(self):
        """
        Collect all visible validation error messages on the page.

        Returns:
            dict: A dictionary where:
                  - Key = field name (e.g., "first_name")
                  - Value = error message text (e.g., "First name is required.")

                  Only fields WITH visible errors are included.

        This method checks each error span. If it's visible, it reads
        the error text and adds it to the dictionary.
        """
        errors = {}

        # Define a mapping of field names to their error locators.
        # This makes the code clean and easy to maintain.
        error_locators = {
            "first_name": self.FIRST_NAME_ERROR,
            "last_name": self.LAST_NAME_ERROR,
            "address": self.ADDRESS_ERROR,
            "city": self.CITY_ERROR,
            "state": self.STATE_ERROR,
            "zip_code": self.ZIP_CODE_ERROR,
            "ssn": self.SSN_ERROR,
            "username": self.USERNAME_ERROR,
            "password": self.PASSWORD_ERROR,
            "confirm_password": self.CONFIRM_PASSWORD_ERROR,
        }

        # Loop through each field and check if its error message is visible.
        for field_name, locator in error_locators.items():
            if self.is_element_visible(locator, timeout=500):
                # If the error is visible, read its text and store it.
                error_text = self.get_text(locator)
                errors[field_name] = error_text

        return errors

    def get_error_for_field(self, field_name):
        """
        Get the validation error message for a specific field.

        Args:
            field_name (str): The field to check. Must be one of:
                              "first_name", "last_name", "address", "city",
                              "state", "zip_code", "ssn", "username",
                              "password", "confirm_password"

        Returns:
            str: The error message text, or empty string if no error.
        """
        # Map field names to their error locators.
        error_map = {
            "first_name": self.FIRST_NAME_ERROR,
            "last_name": self.LAST_NAME_ERROR,
            "address": self.ADDRESS_ERROR,
            "city": self.CITY_ERROR,
            "state": self.STATE_ERROR,
            "zip_code": self.ZIP_CODE_ERROR,
            "ssn": self.SSN_ERROR,
            "username": self.USERNAME_ERROR,
            "password": self.PASSWORD_ERROR,
            "confirm_password": self.CONFIRM_PASSWORD_ERROR,
        }

        locator = error_map.get(field_name)
        if locator and self.is_element_visible(locator, timeout=500):
            return self.get_text(locator)
        return ""
