import os

import allure
from playwright.sync_api import expect
from pytest_bdd import given, parsers, then, when

from pages.accounts_overview_page import AccountsOverviewPage
from pages.bill_pay_page import BillPayPage
from pages.customer_care_page import CustomerCarePage
from pages.find_transactions_page import FindTransactionsPage
from pages.forgot_login_page import ForgotLoginPage
from pages.fund_transfer_page import FundTransferPage
from pages.login_page import LoginPage
from pages.open_new_account_page import OpenNewAccountPage
from pages.register_page import RegisterPage
from pages.request_loan_page import RequestLoanPage
from pages.update_profile_page import UpdateProfilePage
from utilities.data_manager import get_data_manager
from utilities.random_generator import RandomGenerator
from utilities.session_store import SessionStore


def _read_case(test_case_id):
    return get_data_manager().get_test_data(test_case_id)


def _prepare_registration_data(test_case_id):
    test_case = _read_case(test_case_id)
    test_data = dict(test_case["test_data"])
    original_username = test_data.get("username", "")
    if original_username:
        test_data["username"] = RandomGenerator.generate_unique_username(original_username)
    return test_case, test_data


def _resolve_login_credentials(test_case_id):
    test_case = _read_case(test_case_id)
    test_data = dict(test_case["test_data"])
    if test_case_id == "TC_02_001" or test_data.get("username") == "DYNAMIC_REDIS":
        username = SessionStore.get("username")
        password = SessionStore.get("password")
        if username is None or password is None:
            username = os.environ.get("PARABANK_USERNAME")
            password = os.environ.get("PARABANK_PASSWORD")
        assert username is not None, "FAIL: Redis session username is missing. Registration (TC_01_001) must run first."
        assert password is not None, "FAIL: Redis session password is missing. Registration (TC_01_001) must run first."
        return str(username), str(password)

    return str(test_data.get("username", "")), str(test_data.get("password", ""))


def _ensure_shared_session(page):
    assert page is not None
    return page


def _normalize_page_name(page_name):
    page_name = page_name.strip().lower()
    aliases = {
        "open new account": "open account",
        "open new account page": "open account",
        "transfer funds": "fund transfer",
        "transfer funds page": "fund transfer",
        "update contact info": "update profile",
        "update contact info page": "update profile",
        "contact info": "update profile",
        "contact info page": "update profile",
    }
    return aliases.get(page_name, page_name)


@given("the shared browser session is available")
def _shared_session_available(page):
    _ensure_shared_session(page)


@given(parsers.parse("I am on the {page_name} page"))
def _go_to_page(page, page_name):
    page_name = _normalize_page_name(page_name)
    with allure.step(f"Navigate to {page_name} page"):
        if page_name == "registration":
            RegisterPage(page).open()
        elif page_name == "login":
            LoginPage(page).ensure_on_login_page()
        elif page_name == "open account":
            OpenNewAccountPage(page).open()
        elif page_name == "accounts overview":
            AccountsOverviewPage(page).open()
        elif page_name == "fund transfer":
            FundTransferPage(page).open()
        elif page_name == "bill pay":
            BillPayPage(page).open()
        elif page_name == "find transactions":
            FindTransactionsPage(page).open()
        elif page_name == "update profile":
            UpdateProfilePage(page).open()
        elif page_name == "request loan":
            RequestLoanPage(page).open()
        elif page_name == "forgot login info":
            ForgotLoginPage(page).open()
        elif page_name == "customer care":
            CustomerCarePage(page).open()
        else:
            raise AssertionError(f"Unsupported page name in BDD feature: {page_name}")


@given(parsers.parse("the user navigates to the ParaBank {page_name} page"))
def _business_navigate_to_page(page, page_name):
    _go_to_page(page, page_name)


@given("the user is signed in to ParaBank")
def _business_signed_in(page):
    _ensure_shared_session(page)

    with allure.step("Ensure user is signed in to ParaBank (session via Redis)"):
        login_page = LoginPage(page)
        if login_page.is_authenticated():
            return

        stored_username = SessionStore.get("username") or os.environ.get("PARABANK_USERNAME")
        stored_password = SessionStore.get("password") or os.environ.get("PARABANK_PASSWORD")
        if stored_username is None or stored_password is None:
            raise AssertionError(
                "FAIL: Registration credentials were not persisted in Redis SessionStore. "
                "The shared session cannot be restored."
            )

        login_page.ensure_on_login_page()
        login_page.fill_login_form(str(stored_username), str(stored_password))
        login_page.click_login()
        assert login_page.is_login_successful(), (
            "FAIL: The shared ParaBank session could not be restored for the next BDD step."
        )


@when(parsers.parse("the user opens the {page_name} page"))
def _business_open_page(page, page_name):
    _go_to_page(page, page_name)


@when(parsers.parse("the user submits the registration form for \"{test_case_id}\""))
def _business_submit_registration(page, test_case_id):
    with allure.step(f"Submit registration form for {test_case_id} (MySQL dataset)"):
        _execute_registration_impl(page, test_case_id)


@when(parsers.parse("the user enters the username for \"{test_case_id}\""))
def _business_enter_login_username(page, test_case_id):
    with allure.step(f"Enter username for {test_case_id}"):
        login_page = LoginPage(page)
        login_page.wait_for_element(login_page.USERNAME_INPUT, timeout=5000)
        username, _ = _resolve_login_credentials(test_case_id)
        login_page.fill_field(login_page.USERNAME_INPUT, str(username))
        SessionStore.set("current_login_username", str(username))


@when(parsers.parse("the user enters the password for \"{test_case_id}\""))
def _business_enter_login_password(page, test_case_id):
    with allure.step(f"Enter password for {test_case_id}"):
        login_page = LoginPage(page)
        _, password = _resolve_login_credentials(test_case_id)
        login_page.fill_field(login_page.PASSWORD_INPUT, str(password))
        SessionStore.set("current_login_password", str(password))


@when("the user clicks the Login button")
def _business_click_login(page):
    with allure.step("Click Login button"):
        LoginPage(page).click_login()


@when(parsers.parse("the user creates the account using the dataset for \"{test_case_id}\""))
def _business_create_account(page, test_case_id):
    with allure.step(f"Create new account for {test_case_id} (Excel dataset)"):
        _execute_open_account(page, test_case_id)


@when(parsers.parse("the user transfers funds using the dataset for \"{test_case_id}\""))
def _business_transfer_funds(page, test_case_id):
    with allure.step(f"Transfer funds for {test_case_id} (Excel dataset)"):
        _execute_fund_transfer(page, test_case_id)


@when(parsers.parse("the user submits the bill payment using the dataset for \"{test_case_id}\""))
def _business_bill_pay(page, test_case_id):
    with allure.step(f"Submit bill payment for {test_case_id} (MySQL dataset)"):
        _execute_bill_pay(page, test_case_id)


@when(parsers.parse("the user searches for transactions using the dataset for \"{test_case_id}\""))
def _business_find_transactions(page, test_case_id):
    with allure.step(f"Search transactions for {test_case_id} (Excel dataset)"):
        _execute_find_transactions(page, test_case_id)


@when(parsers.parse("the user updates the contact information using the dataset for \"{test_case_id}\""))
def _business_update_profile(page, test_case_id):
    with allure.step(f"Update contact information for {test_case_id} (MySQL dataset)"):
        _execute_update_profile(page, test_case_id)


@when(parsers.parse("the user submits the loan request using the dataset for \"{test_case_id}\""))
def _business_request_loan(page, test_case_id):
    with allure.step(f"Submit loan request for {test_case_id} (Excel dataset)"):
        _execute_request_loan(page, test_case_id)


@when(parsers.parse("the user looks up the login information using the dataset for \"{test_case_id}\""))
def _business_forgot_login_info(page, test_case_id):
    with allure.step(f"Look up login info for {test_case_id} (MySQL + Redis dataset)"):
        _execute_forgot_login_info(page, test_case_id)


@when(parsers.parse("the user submits the customer care request using the dataset for \"{test_case_id}\""))
def _business_customer_care(page, test_case_id):
    with allure.step(f"Submit customer care request for {test_case_id} (MySQL dataset)"):
        _execute_customer_care(page, test_case_id)


def _execute_registration_impl(page, test_case_id):
    _, test_data = _prepare_registration_data(test_case_id)
    reg_page = RegisterPage(page)
    reg_page.fill_registration_form(test_data)
    reg_page.click_register()

    if test_case_id == "TC_01_001":
        SessionStore.set("username", test_data["username"])
        SessionStore.set("password", test_data["password"])
        SessionStore.set("first_name", test_data["first_name"])
        SessionStore.set("last_name", test_data["last_name"])
        SessionStore.set("address", test_data["address"])
        SessionStore.set("city", test_data["city"])
        SessionStore.set("state", test_data["state"])
        SessionStore.set("zip_code", test_data["zip_code"])
        SessionStore.set("ssn", test_data["ssn"])


def _execute_open_account(page, test_case_id):
    test_case = _read_case(test_case_id)
    test_data = test_case["test_data"]
    dm = get_data_manager()
    account_type = test_data.get("account_type") or dm.get_redis_data(
        "reusable:default_savings_type", "SAVINGS"
    )
    open_page = OpenNewAccountPage(page)
    open_page.open()
    open_page.select_account_type(account_type)
    open_page.select_existing_account(index=0)
    open_page.click_open_account()


def _execute_fund_transfer(page, test_case_id):
    test_case = _read_case(test_case_id)
    test_data = dict(test_case["test_data"])
    overview_page = AccountsOverviewPage(page)
    overview_page.open()
    count = overview_page.get_account_count()
    if count < 2:
        default_type = get_data_manager().get_redis_data(
            "reusable:default_savings_type", "SAVINGS"
        )
        open_page = OpenNewAccountPage(page)
        open_page.open()
        open_page.select_account_type(default_type)
        open_page.select_existing_account(index=0)
        open_page.click_open_account()
        assert open_page.is_account_opened(), "FAIL: Second account could not be opened for fund transfer setup."
        overview_page.open()
        count = overview_page.get_account_count()
    assert count >= 2, f"FAIL: Expected at least 2 accounts, found {count}."
    from_acc = overview_page.get_account_number(0)
    to_acc = overview_page.get_account_number(1)

    if test_case_id == "TC_05_002":
        SessionStore.set("ft_from_acc", from_acc)
        SessionStore.set("ft_to_acc", to_acc)
        SessionStore.set(
            "ft_initial_from_bal",
            overview_page.parse_balance(overview_page.get_account_balance(0)),
        )
        SessionStore.set(
            "ft_initial_to_bal",
            overview_page.parse_balance(overview_page.get_account_balance(1)),
        )
        SessionStore.set("ft_amount", float(test_data["amount"]))

    if test_case_id == "TC_05_003":
        source_balance = overview_page.parse_balance(overview_page.get_account_balance(0))
        excess_offset = float(test_data["excess_offset"])
        test_data["amount"] = str(source_balance + excess_offset)
    elif test_case_id == "TC_05_005":
        to_acc = from_acc

    transfer_page = FundTransferPage(page)
    transfer_page.open()
    transfer_page.wait_for_accounts_loaded()
    transfer_page.enter_amount(test_data["amount"])
    transfer_page.select_from_account(from_acc)
    transfer_page.select_to_account(to_acc)
    transfer_page.click_transfer()


def _execute_bill_pay(page, test_case_id):
    test_case = _read_case(test_case_id)
    test_data = test_case["test_data"]
    overview_page = AccountsOverviewPage(page)
    overview_page.open()
    count = overview_page.get_account_count()
    assert count >= 1, f"FAIL: Expected at least 1 account for Bill Pay, found {count}."
    source_account = overview_page.get_account_number(0)
    SessionStore.set("last_source_account", source_account)

    bill_pay_page = BillPayPage(page)
    bill_pay_page.open()
    bill_pay_page.wait_for_accounts_loaded()
    bill_pay_page.fill_form(test_data)
    bill_pay_page.select_from_account(source_account)
    bill_pay_page.click_send_payment()


def _execute_find_transactions(page, test_case_id):
    test_case = _read_case(test_case_id)
    test_data = test_case["test_data"]

    overview_page = AccountsOverviewPage(page)
    overview_page.open()
    account_count = overview_page.get_account_count()
    assert account_count >= 1, f"FAIL: Expected at least 1 account for Find Transactions, found {account_count}."
    account_number = overview_page.get_account_number(0)

    find_page = FindTransactionsPage(page)
    find_page.open()
    find_page.wait_for_accounts_loaded()
    find_page.select_account(account_number)

    if test_case_id == "TC_07_001":
        return

    if "transaction_id" in test_data:
        find_page.search_by_transaction_id(test_data["transaction_id"])
    elif "transaction_date" in test_data:
        find_page.search_by_transaction_date(test_data["transaction_date"])
    elif "from_date" in test_data and "to_date" in test_data:
        find_page.search_by_date_range(test_data["from_date"], test_data["to_date"])
    elif "amount" in test_data:
        find_page.search_by_amount(test_data["amount"])
    elif test_case_id == "TC_07_006":
        find_page.submit_empty_id_search()
    else:
        find_page.submit_empty_search_expecting_error()


def _execute_update_profile(page, test_case_id):
    test_case = _read_case(test_case_id)
    test_data = test_case["test_data"]
    update_profile_page = UpdateProfilePage(page)
    update_profile_page.open()
    update_profile_page.wait_for_form_loaded()
    update_profile_page.fill_form(test_data)
    update_profile_page.click_update_profile()

    if test_case_id == "TC_08_001" and update_profile_page.is_profile_update_successful():
        # Keep Redis-backed customer profile in sync for downstream Forgot Login Info (TC_10_001).
        for field in ("first_name", "last_name", "address", "city", "state", "zip_code"):
            if test_data.get(field):
                SessionStore.set(field, test_data[field])


def _execute_request_loan(page, test_case_id):
    test_case = _read_case(test_case_id)
    test_data = test_case["test_data"]
    loan_page = RequestLoanPage(page)
    loan_page.open()
    loan_page.wait_for_accounts_loaded()
    loan_page.enter_loan_amount(test_data["loan_amount"])
    loan_page.enter_down_payment(test_data["down_payment"])
    loan_page.select_from_account(index=0)
    loan_page.click_apply_now()


def _execute_forgot_login_info(page, test_case_id):
    test_case = _read_case(test_case_id)
    test_data = dict(test_case["test_data"])
    if test_case_id == "TC_10_001":
        for field in ("first_name", "last_name", "address", "city", "state", "zip_code", "ssn"):
            stored_value = SessionStore.get(field)
            if stored_value is not None:
                test_data[field] = stored_value
    forgot_page = ForgotLoginPage(page)
    forgot_page.open()
    forgot_page.fill_lookup_form(test_data)
    forgot_page.click_find_my_login_info()


def _execute_customer_care(page, test_case_id):
    test_case = _read_case(test_case_id)
    test_data = test_case["test_data"]
    care_page = CustomerCarePage(page)
    care_page.open()
    care_page.fill_customer_care_form(test_data)
    care_page.click_send_to_customer_care()


@then(parsers.parse("the registration outcome should match the expected result for \"{test_case_id}\""))
def _assert_registration_result(page, test_case_id):
    with allure.step(f"Verify registration outcome for {test_case_id}"):
        reg_page = RegisterPage(page)
        if test_case_id == "TC_01_001":
            assert reg_page.is_registration_successful(), "FAIL: Registration failed - success message not found on page!"
            expected_msg = get_data_manager().get_redis_data(
                "reusable:expected_registration_success",
                "Your account was created successfully. You are now logged in.",
            )
            assert reg_page.get_success_message() == expected_msg, (
                f"FAIL: Wrong success message!\nExpected: {expected_msg}\nActual: {reg_page.get_success_message()}"
            )
            stored_username = str(SessionStore.get("username") or "")
            assert stored_username in reg_page.get_welcome_message(), (
                "FAIL: Username not found in welcome message!"
            )
        elif test_case_id == "TC_01_002":
            first_name_error_locator = reg_page.page.locator(reg_page.FIRST_NAME_ERROR)
            expect(first_name_error_locator).to_be_visible(timeout=5000)
            assert not reg_page.is_welcome_heading_visible(timeout=1000), (
                "FAIL: Registration should NOT have succeeded with empty required fields!"
            )
            errors = reg_page.get_validation_errors()
            for field in ["first_name", "last_name", "state", "zip_code", "password", "confirm_password"]:
                assert field in errors, f"FAIL: Expected validation error for '{field}' but none was found."
        elif test_case_id in {"TC_01_003", "TC_01_004", "TC_01_005"}:
            bug_id = _read_case(test_case_id).get("bug_id", "BUG_REG")
            assert not reg_page.is_registration_successful(), (
                f"{bug_id}: Application unexpectedly accepted invalid registration data for {test_case_id}."
            )


@then(parsers.parse("the login result should match the expected result for \"{test_case_id}\""))
def _assert_login_result(page, test_case_id):
    with allure.step(f"Verify login result for {test_case_id}"):
        login_page = LoginPage(page)
        if test_case_id == "TC_02_001":
            account_heading = login_page.page.locator(login_page.ACCOUNT_OVERVIEW_HEADING)
            expect(account_heading).to_be_visible(timeout=10000)
            current_url = login_page.get_current_url()
            assert "index.htm" not in current_url, (
                f"FAIL: Browser is still on the Login page after successful login. Current URL: {current_url}"
            )
        elif test_case_id == "TC_02_003":
            error_locator = login_page.page.locator(login_page.ERROR_MESSAGE)
            expect(error_locator).to_be_visible(timeout=5000)
            assert login_page.get_error_message(), "FAIL: Expected validation/error message for empty credentials."
            assert not login_page.is_login_successful(timeout=1000), "FAIL: Login should NOT have succeeded with empty username and password!"


@then(parsers.parse("the new account result should match the expected result for \"{test_case_id}\""))
def _assert_open_account_result(page, test_case_id):
    with allure.step(f"Verify new account creation for {test_case_id}"):
        open_page = OpenNewAccountPage(page)
        assert open_page.is_account_opened(), "FAIL: New account was not created successfully."
        new_acc_id = open_page.get_new_account_number()
        assert new_acc_id, "FAIL: New account number text was not found."
        SessionStore.set(f"opened_account_{test_case_id}", new_acc_id)


@then(parsers.parse("the accounts overview result should match the expected result for \"{test_case_id}\""))
def _assert_accounts_overview_result(page, test_case_id):
    with allure.step(f"Verify accounts overview display for {test_case_id}"):
        overview_page = AccountsOverviewPage(page)
        assert overview_page.is_overview_displayed(), "FAIL: Accounts Overview page did not display successfully."
        assert overview_page.get_account_count() > 0, "FAIL: No accounts were displayed on Accounts Overview page."
        assert overview_page.get_account_number(0), "FAIL: Account number is missing in the first account row."
        assert overview_page.get_account_balance(0), "FAIL: Balance is missing in the first account row."


@then(parsers.parse("the transfer result should match the expected result for \"{test_case_id}\""))
def _assert_fund_transfer_result(page, test_case_id):
    with allure.step(f"Verify fund transfer result for {test_case_id}"):
        transfer_page = FundTransferPage(page)
        if test_case_id == "TC_05_001":
            assert transfer_page.is_transfer_successful(), "FAIL: Transfer result page did not load."
        elif test_case_id == "TC_05_002":
            assert transfer_page.is_transfer_successful(), "FAIL: Transfer result page did not load."
            from_acc = SessionStore.get("ft_from_acc")
            to_acc = SessionStore.get("ft_to_acc")
            init_from = float(SessionStore.get("ft_initial_from_bal"))
            init_to = float(SessionStore.get("ft_initial_to_bal"))
            amount = float(SessionStore.get("ft_amount"))

            overview_page = AccountsOverviewPage(page)
            overview_page.open()
            row_count = overview_page.get_account_count()
            final_from = final_to = None
            for i in range(row_count):
                acc_num = overview_page.get_account_number(i)
                if acc_num == from_acc:
                    final_from = overview_page.parse_balance(overview_page.get_account_balance(i))
                elif acc_num == to_acc:
                    final_to = overview_page.parse_balance(overview_page.get_account_balance(i))
            assert round(final_from, 2) == round(init_from - amount, 2), (
                f"FAIL: Source balance mismatch. Expected {init_from - amount:.2f}, got {final_from}"
            )
            assert round(final_to, 2) == round(init_to + amount, 2), (
                f"FAIL: Destination balance mismatch. Expected {init_to + amount:.2f}, got {final_to}"
            )
        else:
            bug_id = _read_case(test_case_id).get("bug_id", "BUG_FT")
            assert not transfer_page.is_transfer_successful(), (
                f"{bug_id}: {test_case_id} was incorrectly accepted without validation."
            )


@then(parsers.parse("the bill payment result should match the expected result for \"{test_case_id}\""))
def _assert_bill_pay_result(page, test_case_id):
    with allure.step(f"Verify bill payment result for {test_case_id}"):
        bill_pay_page = BillPayPage(page)
        if test_case_id == "TC_06_001":
            assert bill_pay_page.is_payment_successful(), "FAIL: Bill payment completion page did not load."
        elif test_case_id == "TC_06_002":
            bug_id = _read_case(test_case_id).get("bug_id", "BUG_BP_001")
            assert not bill_pay_page.is_payment_successful(), (
                f"{bug_id}: Numeric values were incorrectly accepted by the Bill Pay form."
            )
        elif test_case_id == "TC_06_003":
            errors = bill_pay_page.get_validation_errors()
            for field in ["name", "address", "city", "state", "zipCode", "phoneNumber", "account_empty", "verifyAccount_empty", "amount_empty"]:
                assert field in errors, f"FAIL: Expected validation message for '{field}' but none was displayed."
            assert not bill_pay_page.is_payment_successful(timeout=1000), "FAIL: Payment should not have been processed when mandatory fields are empty."
        elif test_case_id == "TC_06_004":
            mismatch_msg = bill_pay_page.get_error_for_field("verifyAccount_mismatch")
            assert mismatch_msg, "FAIL: Expected mismatch validation message for verify account number."
            assert not bill_pay_page.is_payment_successful(timeout=1000), "FAIL: Payment should not have been processed when account numbers do not match."


@then(parsers.parse("the transaction result should match the expected result for \"{test_case_id}\""))
def _assert_find_transactions_result(page, test_case_id):
    with allure.step(f"Verify transaction search result for {test_case_id}"):
        find_page = FindTransactionsPage(page)
        if test_case_id == "TC_07_001":
            assert find_page.is_find_transactions_page_displayed(), "FAIL: Find Transactions page heading did not load."
            assert find_page.get_result_rows() >= 0, "FAIL: Result row count should be non-negative."
        elif test_case_id == "TC_07_002":
            assert find_page.get_result_rows() == 0, "FAIL: Unknown transaction ID should not display any transaction details."
            assert find_page.has_error_block(), "FAIL: Unknown transaction ID should display an error/message indicating no transaction exists."
        elif test_case_id == "TC_07_003":
            assert find_page.is_result_container_visible(), "FAIL: Transaction result container should be shown after the date search."
        elif test_case_id == "TC_07_004":
            assert find_page.is_result_container_visible(), "FAIL: Transaction result container should be shown after the date-range search."
        elif test_case_id == "TC_07_005":
            assert find_page.is_result_container_visible(), "FAIL: Transaction result container should be shown after the amount search."
        elif test_case_id == "TC_07_006":
            assert find_page.is_find_transactions_page_displayed(), "FAIL: Find Transactions page should still be visible after submitting an empty search."


@then(parsers.parse("the contact info result should match the expected result for \"{test_case_id}\""))
def _assert_update_profile_result(page, test_case_id):
    with allure.step(f"Verify contact info update result for {test_case_id}"):
        update_profile_page = UpdateProfilePage(page)
        if test_case_id == "TC_08_001":
            assert update_profile_page.is_profile_update_successful(), "FAIL: Profile update result page did not load."
        elif test_case_id == "TC_08_002":
            error_msg = update_profile_page.get_error_for_field("firstName")
            assert error_msg, "FAIL: Expected validation message for required first name."
            assert not update_profile_page.is_profile_update_successful(timeout=1000), "FAIL: Profile should not have been updated when a required field is empty."
        elif test_case_id in {"TC_08_003", "TC_08_004", "TC_08_005", "TC_08_006"}:
            bug_id = _read_case(test_case_id).get("bug_id", "BUG_UP")
            assert not update_profile_page.is_profile_update_successful(), (
                f"{bug_id}: Invalid contact profile update unexpectedly succeeded for {test_case_id}."
            )


@then(parsers.parse("the loan request result should match the expected result for \"{test_case_id}\""))
def _assert_request_loan_result(page, test_case_id):
    with allure.step(f"Verify loan request result for {test_case_id}"):
        loan_page = RequestLoanPage(page)
        if test_case_id == "TC_09_001":
            assert loan_page.is_result_displayed(), "FAIL: Loan result page did not load."
            assert loan_page.is_loan_approved(), "FAIL: Expected Approved status."
        elif test_case_id == "TC_09_002":
            assert loan_page.is_result_displayed(), "FAIL: Loan result page did not load."
            assert loan_page.is_loan_denied(), "FAIL: Expected Denied status for excessive down payment."
        elif test_case_id in {"TC_09_003", "TC_09_004", "TC_09_005"}:
            assert loan_page.is_error_visible() or "error" in loan_page.get_current_url() or loan_page.is_loan_denied(), (
                "FAIL: Expected error screen or denial."
            )
        elif test_case_id == "TC_09_006":
            assert not (loan_page.is_result_displayed() and loan_page.is_loan_approved()), (
                "FAIL: Loan Amount equal to Down Payment was approved unexpectedly."
            )


@then(parsers.parse("the forgot login info result should match the expected result for \"{test_case_id}\""))
def _assert_forgot_login_info_result(page, test_case_id):
    with allure.step(f"Verify forgot login info result for {test_case_id}"):
        forgot_page = ForgotLoginPage(page)
        if test_case_id == "TC_10_001":
            assert forgot_page.is_result_displayed(), "FAIL: Customer Lookup result panel did not load after submitting valid data."
            result_text = forgot_page.get_result_text()
            stored_username = str(SessionStore.get("username") or "")
            stored_password = str(SessionStore.get("password") or "")
            assert stored_username in result_text, "FAIL: Expected username in lookup result."
            assert stored_password in result_text, "FAIL: Expected password in lookup result."
        elif test_case_id == "TC_10_002":
            assert forgot_page.is_error_visible(), "FAIL: Expected lookup error page/message for invalid customer information."
        elif test_case_id == "TC_10_003":
            errors = forgot_page.get_validation_errors()
            for field in ["first_name", "last_name", "address", "city", "state", "zip_code", "ssn"]:
                assert field in errors, f"FAIL: Expected validation message for '{field}' but none was displayed."


@then(parsers.parse("the customer care result should match the expected result for \"{test_case_id}\""))
def _assert_customer_care_result(page, test_case_id):
    with allure.step(f"Verify customer care result for {test_case_id}"):
        care_page = CustomerCarePage(page)
        if test_case_id == "TC_11_001":
            assert care_page.is_confirmation_displayed(), "FAIL: Customer Care confirmation message was not displayed for a valid request."
            expected_kw = get_data_manager().get_redis_data(
                "reusable:customer_care_success_keyword", "Thank you"
            )
            assert expected_kw in care_page.get_result_text(), (
                "FAIL: Expected confirmation text but got an unexpected result."
            )
        elif test_case_id == "TC_11_002":
            errors = care_page.get_validation_errors()
            for field in ["name", "email", "phone", "message"]:
                assert field in errors, f"FAIL: Expected validation message for '{field}' but none was displayed."
            assert not care_page.is_confirmation_displayed(), "FAIL: Empty fields were accepted unexpectedly."
        elif test_case_id in {"TC_11_003", "TC_11_004", "TC_11_005", "TC_11_006", "TC_11_007"}:
            bug_id = _read_case(test_case_id).get("bug_id", "BUG_CC")
            assert not care_page.is_confirmation_displayed(), (
                f"{bug_id}: Customer Care request unexpectedly succeeded for {test_case_id}."
            )
