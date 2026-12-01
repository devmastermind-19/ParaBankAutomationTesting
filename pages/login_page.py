"""
login_page.py - Login Page Object
===================================

This class represents the ParaBank Login page using the
Page Object Model (POM) design pattern.

WHY A SEPARATE PAGE OBJECT?
----------------------------
Just like RegisterPage, all locators and interactions for the Login
page live here. Tests never touch selectors directly — they call
clean methods like login_page.fill_login_form(username, password).

If ParaBank updates their login form HTML, we update only THIS file.
All three login tests continue to work without any changes.

PAGE URL: https://parabank.parasoft.com/parabank/index.htm

FORM FIELDS (from actual ParaBank page inspection):
----------------------------------------------------
Field           | Locator                          | Type
----------------|----------------------------------|----------
Username        | input[name='username']           | text
Password        | input[name='password']           | password
Log In Button   | input[value='Log In']            | submit

POST-LOGIN ELEMENTS:
--------------------
Element              | Locator                      | Condition
---------------------|------------------------------|----------
Accounts Overview h2 | #rightPanel h2               | Login SUCCESS
Error message        | #rightPanel .error           | Login FAILURE (any)
"""

from pages.base_page import BasePage   # Inherit all reusable browser methods
from utilities.config import Config


class LoginPage(BasePage):
    """
    LoginPage contains all locators and methods for the ParaBank
    login form page.

    It inherits from BasePage, so it can use fill_field(), click_element(),
    get_text(), is_element_visible(), wait_for_element(), etc.
    """

    # ===================================================================
    # URL - The web address of the ParaBank login page
    # ===================================================================
    URL = f"{Config.BASE_URL}/index.htm"

    # ===================================================================
    # LOCATORS - CSS selectors to find each element on the page
    # ===================================================================

    # --- Login Form Fields ---
    USERNAME_INPUT = "input[name='username']"   # Username text field
    PASSWORD_INPUT = "input[name='password']"   # Password field

    # --- Login Button ---
    LOGIN_BUTTON = "input[value='Log In']"       # The submit button

    # --- Logout Link ---
    LOGOUT_LINK = "a:has-text('Log Out')"          # Visible when the user is logged in

    # --- Post-Login Success Elements ---
    # After a successful login, ParaBank renders:
    #     <h1 class="title">Accounts Overview</h1>
    # inside #rightPanel.
    #
    # IMPORTANT: ParaBank also renders <h1 class="title">Error!</h1> in
    # #rightPanel on failed logins. Using "#rightPanel h1.title" alone
    # matches BOTH headings, causing Playwright strict-mode violations in
    # TC_02_001 and false-positive is_login_successful() returns in TC_02_003.
    #
    # The :has-text() filter makes the locator unambiguous — it only matches
    # the heading that contains "Accounts Overview".
    ACCOUNT_OVERVIEW_HEADING = "#rightPanel h1.title:has-text('Accounts Overview')"

    # --- Login Error Elements ---
    # ParaBank displays an error paragraph with class "error" when:
    #   - Credentials are invalid: "The username and password could not be verified."
    #   - Fields are empty:        "Please enter a username and password."
    ERROR_MESSAGE = "#rightPanel .error"

    # ===================================================================
    # METHODS - Actions we can perform on the login page
    # ===================================================================

    def open(self):
        """
        Navigate to the ParaBank login page.

        Calls the parent BasePage.navigate_to() with the login URL.
        Includes retry logic inherited from BasePage for network resilience.
        """
        self.navigate_to(self.URL)

    def fill_login_form(self, username, password):
        """
        Fill the username and password fields on the login form.

        Args:
            username (str): The username to enter.
                            Example: "mubash4k9j2p" (dynamically generated)
            password (str): The password to enter.
                            Example: "Pass@123"

        Each fill_field() call (from BasePage):
          1. Finds the input field by its CSS selector.
          2. Clears any pre-existing text.
          3. Types the new value.
        """
        self.fill_field(self.USERNAME_INPUT, username)
        self.fill_field(self.PASSWORD_INPUT, password)

    def click_login(self):
        """
        Click the 'Log In' button to submit the login form.

        After clicking, ParaBank will either:
        - Redirect to the Account Overview page (valid credentials).
        - Stay on the Login page and show an error message (invalid/empty).
        """
        self.click_element(self.LOGIN_BUTTON)

    def ensure_on_login_page(self):
        """
        Ensure the shared browser session is logged out and ready on the login form.
        Skips redundant logout/navigation round-trips if already logged out on index.htm.
        """
        if self.is_element_visible(self.LOGOUT_LINK, timeout=800):
            try:
                self.logout()
            except Exception:
                pass

        try:
            self.page.context.clear_cookies()
        except Exception:
            pass

        try:
            self.page.evaluate("window.localStorage.clear(); window.sessionStorage.clear();")
        except Exception:
            pass

        current_url = self.get_current_url() or ""
        if "index.htm" not in current_url or not self.is_element_visible(self.USERNAME_INPUT, timeout=800):
            self.open()
            self.wait_for_element(self.USERNAME_INPUT, timeout=10000)

    def is_authenticated(self):
        """Return True when the shared Playwright page already has a live ParaBank session."""
        return self.is_element_visible(self.LOGOUT_LINK, timeout=1200)

    def is_login_successful(self, timeout=10000):
        """
        Check whether the login was successful.
        """
        return self.is_element_visible(
            self.ACCOUNT_OVERVIEW_HEADING, timeout=timeout
        )

    def get_error_message(self):
        """
        Get the error message shown after a failed login attempt.

        Returns:
            str: The error text displayed in the error paragraph.
                 Examples:
                   "The username and password could not be verified."
                   "Please enter a username and password."
                 Returns empty string if no error text is present.

        The live application may render the message inside the page state
        without exposing it as a truly visible Playwright locator on the
        shared-session page. Reading the element text content directly is
        therefore more reliable than requiring the locator to be visible.
        """
        error_text = self.get_text(self.ERROR_MESSAGE)
        if error_text:
            return error_text

        right_panel_text = self.get_text("#rightPanel")
        if "Error!" in right_panel_text:
            return right_panel_text.replace("Error!", "", 1).strip()
        return ""

    def is_error_visible(self):
        """
        Check whether any login error message is currently visible.

        Returns:
            bool: True if the error element is present and visible.
                  False otherwise.

        Use this for fast boolean checks in test assertions,
        instead of reading the full error text when not needed.
        """
        return bool(self.get_error_message()) or self.is_element_visible(self.ERROR_MESSAGE, timeout=5000)

    def logout(self):
        """
        Click the Log Out link if the user is currently logged in.

        This is used to reset the shared browser session back to the
        login page before running subsequent login tests.
        """
        if self.is_element_visible(self.LOGOUT_LINK, timeout=5000):
            self.click_element(self.LOGOUT_LINK)
            self.wait_for_element(self.USERNAME_INPUT, timeout=10000)

    def get_current_url(self):
        """
        Get the current browser URL.

        Returns:
            str: The full URL of the current page.
                 Use this to assert the browser did NOT leave the login page
                 after an invalid or empty login attempt.

        Example assertion:
            assert "index.htm" in login_page.get_current_url()
        """
        return self.page.url
