"""
base_page.py - Base Page Class (Parent of all page objects)
============================================================

This is the foundation of the Page Object Model (POM) design pattern.
Every page class in our framework will inherit from this BasePage class.

WHY DO WE NEED A BASE PAGE?
----------------------------
Instead of writing the same browser interaction code (click, fill, wait, etc.)
in every page class, we write it once here. All page classes inherit these
reusable methods. This follows the DRY principle (Don't Repeat Yourself).

HOW IT WORKS:
-------------
1. The BasePage receives a Playwright 'page' object in its constructor.
2. It provides wrapper methods around Playwright's API for common actions.
3. Child classes (like RegisterPage) call these methods instead of
   interacting with Playwright directly.
"""

import os  # For creating directories (used in screenshot method)


class BasePage:
    """
    BasePage is the parent class for all page objects in the framework.

    It wraps Playwright's page methods into simple, reusable functions
    that any page class can use.

    Attributes:
        page: The Playwright page object (represents a browser tab).
    """

    def __init__(self, page):
        """
        Constructor - called when we create a BasePage (or any child page).

        Args:
            page: Playwright page object passed from the test fixture.
                  This object controls the browser tab.
        """
        # Store the Playwright page object so all methods can use it.
        self.page = page

    def navigate_to(self, url, retries=3):
        """
        Open a URL in the browser. Supports retries in case of network drops/errors.

        Args:
            url (str): The full URL to navigate to.
                       Example: "https://parabank.parasoft.com/parabank/register.htm"
            retries (int): Number of navigation attempts.
        """
        for attempt in range(retries):
            try:
                # Set a reasonable timeout (15 seconds) for page navigation
                self.page.goto(url, wait_until="domcontentloaded", timeout=15000)
                return
            except Exception as e:
                if attempt == retries - 1:
                    # Raise the exception on the last attempt
                    raise e
                print(f"\n[WARNING] Navigation failed: {e}. Retrying ({attempt + 1}/{retries})...")
                # Wait for a short network idle period before retrying.
                try:
                    self.page.wait_for_load_state("domcontentloaded", timeout=2000)
                except Exception:
                    pass

    def fill_field(self, locator, value):
        """
        Type text into an input field.

        Args:
            locator (str): CSS selector or Playwright locator string
                           to find the input field.
                           Example: "#customer\\.firstName"
            value (str):   The text to type into the field.
                           Example: "Mubashra"
        """
        # page.fill() clears the field first, then types the value.
        # This is safer than page.type() because it replaces any existing text.
        self.page.fill(locator, value)

    def click_element(self, locator):
        """
        Click on an element (button, link, checkbox, etc.).

        Args:
            locator (str): CSS selector to find the element.
                           Example: "input[value='Register']"
        """
        # page.click() finds the element and clicks it.
        # Playwright automatically waits for the element to be visible
        # and clickable before clicking.
        self.page.click(locator)

    def get_text(self, locator):
        """
        Get the visible text content of an element.

        Args:
            locator (str): CSS selector to find the element.

        Returns:
            str: The text content of the element, with whitespace trimmed.
                 Example: "Your account was created successfully."
        """
        # text_content() returns the raw text inside the element.
        # We strip() to remove any leading/trailing whitespace.
        text = self.page.text_content(locator)
        return text.strip() if text else ""

    def is_element_visible(self, locator, timeout=3000):
        """
        Check if an element is visible on the page.

        Args:
            locator (str):    CSS selector to find the element.
            timeout (int):    How long to wait (in milliseconds) before
                              deciding the element is not visible.
                              Default: 3000ms (3 seconds).

        Returns:
            bool: True if the element is visible, False otherwise.
        """
        try:
            # is_visible() returns True/False immediately.
            # We first wait briefly to give the page time to render.
            self.page.wait_for_selector(locator, timeout=timeout, state="visible")
            return True
        except Exception:
            # If the element doesn't appear within the timeout, return False.
            return False

    def wait_for_element(self, locator, timeout=10000):
        """
        Wait for an element to appear on the page.

        Args:
            locator (str):    CSS selector to find the element.
            timeout (int):    Maximum wait time in milliseconds.
                              Default: 10000ms (10 seconds).

        This is useful when we need to wait for a page to load after
        submitting a form (e.g., waiting for the success message).
        """
        # wait_for_selector() pauses execution until the element appears.
        # If it doesn't appear within the timeout, it raises an error.
        self.page.wait_for_selector(locator, timeout=timeout)

    def take_screenshot(self, name):
        """
        Capture a screenshot and save it to the screenshots/ folder.

        Args:
            name (str): The filename for the screenshot (without extension).
                        Example: "TC_01_001_failure"

        Returns:
            str: The full file path of the saved screenshot.

        The screenshot is saved as a PNG file in the 'screenshots/' directory
        at the project root. The directory is created automatically if it
        doesn't exist.
        """
        # Build the path to the screenshots directory.
        # os.path.dirname(__file__) gives us the 'pages/' directory.
        # We go one level up (..) to reach the project root.
        project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        screenshots_dir = os.path.join(project_root, "screenshots")

        # Create the screenshots directory if it doesn't exist yet.
        os.makedirs(screenshots_dir, exist_ok=True)

        # Build the full file path for the screenshot.
        filepath = os.path.join(screenshots_dir, f"{name}.png")

        # page.screenshot() captures the current state of the browser page
        # and saves it as a PNG image file.
        self.page.screenshot(path=filepath)

        # Return the path so we can log it or use it in reports.
        return filepath

    def scroll_to_element(self, locator):
        """
        Scroll the element specified by the locator into view.

        Args:
            locator (str): CSS selector of the element to scroll to.
        """
        # scroll_into_view_if_needed() scrolls the browser window/container
        # so that the element becomes visible to the user.
        self.page.locator(locator).scroll_into_view_if_needed()

