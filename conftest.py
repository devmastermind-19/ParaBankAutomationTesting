"""
conftest.py - Pytest Configuration, Single-Browser Fixtures, and Allure Hooks
==============================================================================
Manages:
- Sequential ordering of ParaBank BDD tests (TS_01 -> TS_11)
- Single session-scoped Playwright browser, context, and page instance
- Per-test state reset between scenarios without restarting the browser
- Redis reusable data seeding and DataManager lifecycle cleanup
- Professional Allure metadata, steps, failure diagnostics, screenshots,
  console logs, environment.properties, and executor.json
"""

import importlib.metadata
import json
import os
import platform
import re
import shutil
from datetime import datetime, timezone

import allure
import pytest
from playwright.sync_api import sync_playwright

from pages.login_page import LoginPage
from pages.register_page import RegisterPage
from utilities.config import Config
from utilities.data_manager import get_data_manager


PAGE_CONSOLE_LOGS = []
TEST_CASE_CACHE = {}
FAILED_STEPS = {}

# Features that start without requiring an already authenticated session
UNAUTHENTICATED_SERIES = {1, 2, 10}

FEATURE_MAP = {
    1: "Registration",
    2: "Login",
    3: "Open New Account",
    4: "Accounts Overview",
    5: "Fund Transfer",
    6: "Bill Pay",
    7: "Find Transactions",
    8: "Update Contact Info",
    9: "Request Loan",
    10: "Forgot Login Info",
    11: "Customer Care",
}

SENSITIVE_KEYS = {"password", "confirm_password"}


def _log_console_message(message):
    """Record Playwright console and pageerror messages for diagnostics."""
    try:
        PAGE_CONSOLE_LOGS.append(
            {
                "type": getattr(message, "type", "log"),
                "text": getattr(message, "text", ""),
            }
        )
    except Exception:
        pass


def _infer_test_case_id(item):
    """Infer the TC_XX_XXX identifier from the pytest item nodeid."""
    nodeid = getattr(item, "nodeid", "") or ""
    match = re.search(r"TC_(\d{2})_(\d{3})", nodeid)
    if not match:
        return None
    return f"TC_{int(match.group(1)):02d}_{int(match.group(2)):03d}"


def _series_number(tc_id):
    """Return integer feature series number from a TC_XX_XXX identifier."""
    match = re.fullmatch(r"TC_(\d{2})_\d{3}", str(tc_id or ""))
    return int(match.group(1)) if match else None


def _is_real_test_case_id(test_case_id):
    """Return True for managed TC_XX_XXX test case identifiers."""
    return bool(re.fullmatch(r"TC_\d{2}_\d{3}", str(test_case_id or "")))


def _sanitize_payload(data):
    """Mask sensitive fields before attaching test inputs to Allure."""
    if not isinstance(data, dict):
        return data
    sanitized = {}
    for key, value in data.items():
        if key in SENSITIVE_KEYS and value:
            sanitized[key] = "***"
        else:
            sanitized[key] = value
    return sanitized


def _resolve_severity(tc_id, expected_result, bug_id):
    """Assign meaningful Allure severity without smoke/sanity/regression labels."""
    if tc_id and tc_id.endswith("_001"):
        return allure.severity_level.CRITICAL
    if bug_id or str(expected_result).upper() == "FAIL":
        return allure.severity_level.MINOR
    return allure.severity_level.NORMAL


def _extract_failure_summary(report):
    """Extract a concise, readable failure reason from pytest longreprtext."""
    text = getattr(report, "longreprtext", "") or ""
    if not text:
        return "Test failed without detailed traceback."
    for line in reversed(text.splitlines()):
        cleaned = line.strip()
        if cleaned.startswith("E "):
            return cleaned.lstrip("E ").strip()
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    return lines[-1] if lines else "Test failed during execution."


def pytest_configure(config):
    """Register feature-based markers used across the BDD feature files."""
    feature_markers = [
        "registration: Registration feature scenarios",
        "login: Login feature scenarios",
        "open_new_account: Open New Account feature scenarios",
        "accounts_overview: Accounts Overview feature scenarios",
        "fund_transfer: Fund Transfer feature scenarios",
        "bill_pay: Bill Pay feature scenarios",
        "find_transactions: Find Transactions feature scenarios",
        "update_contact_info: Update Contact Info feature scenarios",
        "request_loan: Request Loan feature scenarios",
        "forgot_login_info: Forgot Login Info feature scenarios",
        "customer_care: Customer Care feature scenarios",
    ]
    for marker in feature_markers:
        config.addinivalue_line("markers", marker)


def pytest_collection_modifyitems(session, config, items):
    """Keep managed TC-driven cases and order them sequentially by feature and case ID."""

    def sort_key(item):
        nodeid = item.nodeid
        tc_id = _infer_test_case_id(item)
        if tc_id == "TC_11_007":
            return (1000, 0, nodeid)
        if _is_real_test_case_id(tc_id):
            match = re.search(r"TC_(\d{2})_(\d{3})", tc_id)
            if match:
                return (int(match.group(1)), int(match.group(2)), nodeid)
        return (99, 0, nodeid)

    items[:] = [item for item in items if _is_real_test_case_id(_infer_test_case_id(item))]
    items.sort(key=sort_key)


@pytest.fixture(scope="session", autouse=True)
def data_session():
    """Initialize Redis reusable values at suite start and close DB/Redis at teardown."""
    dm = get_data_manager()
    dm.seed_redis_defaults()
    yield dm
    dm.close()


@pytest.fixture(scope="session")
def playwright_instance():
    """Start the Playwright engine once for the entire test session."""
    pw = sync_playwright().start()
    yield pw
    pw.stop()


@pytest.fixture(scope="session")
def browser(playwright_instance):
    """Launch a single browser instance once and close it only after the final test."""
    browser_type_map = {
        "chromium": playwright_instance.chromium,
        "firefox": playwright_instance.firefox,
        "webkit": playwright_instance.webkit,
    }
    launcher = browser_type_map.get(Config.BROWSER, playwright_instance.chromium)
    launch_args = ["--start-maximized"] if (Config.BROWSER == "chromium" and not Config.HEADLESS) else []

    browser_instance = launcher.launch(
        headless=Config.HEADLESS,
        slow_mo=Config.SLOW_MO,
        args=launch_args,
    )
    print(f"\n[BROWSER] Launched single {Config.BROWSER} instance (headless={Config.HEADLESS})")
    yield browser_instance
    print("\n[BROWSER] Closing single browser instance after test suite completion")
    browser_instance.close()


@pytest.fixture(scope="session")
def context(browser):
    """Create one shared browser context that stays open for the full run."""
    if Config.HEADLESS or Config.BROWSER != "chromium":
        ctx = browser.new_context(viewport={"width": 1440, "height": 900})
    else:
        ctx = browser.new_context(no_viewport=True)
    yield ctx
    try:
        ctx.close()
    except Exception:
        pass


@pytest.fixture(scope="session")
def page(context):
    """Reuse one Playwright page across all sequential scenarios."""
    shared_page = context.new_page()
    shared_page.on("console", _log_console_message)
    shared_page.on(
        "pageerror",
        lambda error: _log_console_message(
            type("ConsoleMessage", (), {"type": "pageerror", "text": str(error)})()
        ),
    )
    yield shared_page


@pytest.fixture(autouse=True)
def reset_test_state(request, page):
    """
    Isolate sequential tests while reusing the same browser instance.

    - For unauthenticated workflows (Registration, Login, Forgot Login Info),
      clear cookies/storage and log out if a previous test left a live session.
    - For authenticated workflows, keep session continuity across steps.
    """
    tc_id = _infer_test_case_id(request.node)
    series = _series_number(tc_id)

    if series in UNAUTHENTICATED_SERIES:
        lp = LoginPage(page)
        if lp.is_element_visible(lp.LOGOUT_LINK, timeout=300):
            try:
                page.goto(f"{Config.BASE_URL}/logout.htm", wait_until="domcontentloaded", timeout=10000)
            except Exception:
                pass
        try:
            page.context.clear_cookies()
        except Exception:
            pass
        try:
            page.evaluate("window.localStorage.clear(); window.sessionStorage.clear();")
        except Exception:
            pass

    yield


@pytest.fixture(scope="function")
def register_page(page):
    """Provide a RegisterPage navigated to the registration URL and clean up session after."""
    reg_page = RegisterPage(page)
    reg_page.open()
    yield reg_page
    try:
        if reg_page.is_element_visible(reg_page.LOGOUT_LINK, timeout=1500):
            reg_page.logout()
    except Exception:
        pass


@pytest.fixture(scope="function")
def login_page(page):
    """Provide a LoginPage normalized to the login screen."""
    lp = LoginPage(page)
    lp.ensure_on_login_page()
    return lp


def pytest_bdd_step_error(request, feature, scenario, step, step_func, step_func_args, exception):
    """Record the exact Gherkin step where a failure occurred for Allure diagnostics."""
    FAILED_STEPS[request.node.nodeid] = f"{step.keyword} {step.name}"


def _apply_allure_metadata(item):
    """Apply rich Allure titles, feature/story hierarchy, severity, tags, and description."""
    tc_id = _infer_test_case_id(item)
    if not _is_real_test_case_id(tc_id):
        return

    series = _series_number(tc_id)
    feature_name = FEATURE_MAP.get(series, "ParaBank")

    scenario_obj = getattr(item, "_scenario", None) or getattr(item, "scenario", None)
    scenario_name = getattr(scenario_obj, "name", None)
    if not scenario_name:
        scenario_name = item.name.split("[", 1)[0].replace("test_", "").replace("_", " ").capitalize()

    payload = TEST_CASE_CACHE.get(item.nodeid)
    if payload is None:
        try:
            payload = get_data_manager().get_test_data(tc_id)
        except Exception as exc:
            payload = {
                "test_case_id": tc_id,
                "test_case_description": item.name,
                "expected_result": "PASS",
                "bug_id": "",
                "data_source": get_data_manager().get_data_source_for_tc(tc_id),
                "test_data": {},
                "load_warning": str(exc),
            }
        TEST_CASE_CACHE[item.nodeid] = payload

    description = payload.get("test_case_description") or item.name
    expected_result = payload.get("expected_result", "PASS")
    bug_id = payload.get("bug_id", "")
    data_source = payload.get("data_source", "Unknown")

    allure.dynamic.parent_suite("ParaBank Web Application")
    allure.dynamic.suite("ParaBank BDD Automation Suite")
    allure.dynamic.sub_suite(feature_name)
    allure.dynamic.feature(feature_name)
    allure.dynamic.story(scenario_name)
    allure.dynamic.title(f"{tc_id} — {description}")
    allure.dynamic.severity(_resolve_severity(tc_id, expected_result, bug_id))
    allure.dynamic.tag(f"source:{data_source}")
    if bug_id:
        allure.dynamic.tag(f"bug:{bug_id}")

    desc_lines = [
        f"**Test Case ID:** `{tc_id}`",
        f"**Feature:** {feature_name}",
        f"**Scenario:** {scenario_name}",
        f"**Data Source:** {data_source}",
        f"**Expected Outcome:** {expected_result}",
    ]
    if bug_id:
        desc_lines.append(f"**Tracked Bug ID:** `{bug_id}`")
    desc_lines.append(f"\n{description}")
    allure.dynamic.description("\n\n".join(desc_lines))


@pytest.hookimpl(tryfirst=True)
def pytest_runtest_setup(item):
    """Apply rich Allure metadata and reset per-test diagnostics before execution."""
    PAGE_CONSOLE_LOGS.clear()
    FAILED_STEPS.pop(item.nodeid, None)
    _apply_allure_metadata(item)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_call(item):
    """Re-apply clean Allure title, story, and description after scenario execution."""
    yield
    _apply_allure_metadata(item)


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Attach test data, logs, screenshots, and failure analysis directly to Allure."""
    outcome = yield
    report = outcome.get_result()

    if report.when not in {"setup", "call"}:
        return
    if report.when == "setup" and not report.failed:
        return

    tc_id = _infer_test_case_id(item) or item.name
    payload = TEST_CASE_CACHE.get(item.nodeid, {})
    data_source = payload.get("data_source", "Unknown")
    expected_result = payload.get("expected_result", "PASS")
    bug_id = payload.get("bug_id", "")
    series = _series_number(tc_id)
    feature_name = FEATURE_MAP.get(series, "ParaBank")

    # Attach safe test dataset used
    safe_dataset = {
        "test_case_id": tc_id,
        "data_source": data_source,
        "expected_result": expected_result,
        "bug_id": bug_id,
        "inputs": _sanitize_payload(payload.get("test_data", {})),
    }
    allure.attach(
        json.dumps(safe_dataset, indent=2),
        name=f"{tc_id}_test_data ({data_source})",
        attachment_type=allure.attachment_type.JSON,
    )

    # Attach browser console / pageerror logs if recorded
    console_snapshot = list(PAGE_CONSOLE_LOGS)
    if console_snapshot:
        formatted_logs = "\n".join(
            f"[{entry.get('type', 'log').upper()}] {entry.get('text', '')}"
            for entry in console_snapshot
        )
        allure.attach(
            formatted_logs,
            name=f"{tc_id}_browser_console_logs",
            attachment_type=allure.attachment_type.TEXT,
        )

    page = item.funcargs.get("page") if hasattr(item, "funcargs") else None
    current_url = "N/A"
    if page:
        try:
            current_url = page.url or "N/A"
        except Exception:
            current_url = "N/A"

    if report.failed:
        failing_step = FAILED_STEPS.get(item.nodeid, "See traceback")
        failure_summary = _extract_failure_summary(report)

        diagnostics = [
            f"Test Case ID   : {tc_id}",
            f"Feature        : {feature_name}",
            f"Failing Step   : {failing_step}",
            f"Data Source    : {data_source}",
            f"Expected Result: {expected_result}",
            f"Actual Status  : FAILED",
            f"Bug ID         : {bug_id or 'None'}",
            f"Page URL       : {current_url}",
            f"Failure Reason : {failure_summary}",
        ]
        allure.attach(
            "\n".join(diagnostics),
            name=f"{tc_id}_failure_analysis",
            attachment_type=allure.attachment_type.TEXT,
        )

        if page:
            try:
                os.makedirs(Config.SCREENSHOTS_DIR, exist_ok=True)
                safe_name = re.sub(r'[<>:"/\\|?*]', "_", item.name)
                screenshot_path = os.path.join(Config.SCREENSHOTS_DIR, f"{safe_name}_FAILED.png")
                screenshot_bytes = page.screenshot(path=screenshot_path, full_page=True)
                allure.attach(
                    screenshot_bytes,
                    name=f"{tc_id}_failure_screenshot",
                    attachment_type=allure.attachment_type.PNG,
                )
                print(f"\n[SCREENSHOT] Saved: {screenshot_path}")
            except Exception as exc:
                print(f"\n[WARNING] Could not capture screenshot: {exc}")


def pytest_sessionfinish(session, exitstatus):
    """Write Allure environment.properties and executor.json after suite completion."""
    results_dir = getattr(session.config.option, "allure_report_dir", None) or Config.ALLURE_RESULTS_DIR
    if not results_dir:
        return
    try:
        pw_version = importlib.metadata.version("playwright")
    except Exception:
        pw_version = "installed"

    try:
        os.makedirs(results_dir, exist_ok=True)
        env_lines = [
            "Application=ParaBank",
            f"Base.URL={Config.BASE_URL}",
            f"Environment={Config.ENVIRONMENT}",
            f"Browser={Config.BROWSER}",
            f"Headless={Config.HEADLESS}",
            "Execution.Mode=Sequential (Single Browser Instance)",
            "Data.Sources=Excel (OpenPyXL), MySQL (PyMySQL), Redis (redis-py)",
            f"Python.Version={platform.python_version()}",
            f"Playwright.Version={pw_version}",
            f"OS={platform.system()} {platform.release()}",
            f"Executed.At.UTC={datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}",
        ]
        with open(os.path.join(results_dir, "environment.properties"), "w", encoding="utf-8") as env_file:
            env_file.write("\n".join(env_lines) + "\n")

        is_ci = os.getenv("GITHUB_ACTIONS", "").lower() == "true"
        executor_payload = {
            "name": "GitHub Actions CI" if is_ci else "Local Pytest Runner",
            "type": "github" if is_ci else "local",
            "buildName": (
                f"Run #{os.getenv('GITHUB_RUN_NUMBER', '1')}"
                if is_ci
                else f"Local Run ({datetime.now().strftime('%Y-%m-%d %H:%M')})"
            ),
            "buildUrl": (
                f"{os.getenv('GITHUB_SERVER_URL', '')}/{os.getenv('GITHUB_REPOSITORY', '')}/actions/runs/{os.getenv('GITHUB_RUN_ID', '')}"
                if is_ci
                else ""
            ),
        }
        with open(os.path.join(results_dir, "executor.json"), "w", encoding="utf-8") as exec_file:
            json.dump(executor_payload, exec_file, indent=2)

        # Preserve prior Allure report history so the Trend widget populates across runs
        project_root = os.path.dirname(os.path.abspath(__file__))
        prev_history_dir = os.path.join(project_root, "allure-report", "history")
        target_history_dir = os.path.join(results_dir, "history")
        if os.path.isdir(prev_history_dir):
            shutil.copytree(prev_history_dir, target_history_dir, dirs_exist_ok=True)
    except Exception as exc:
        print(f"[WARNING] Could not write Allure metadata files: {exc}")
