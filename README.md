# ParaBank BDD + POM UI Automation Framework

A maintainable, data-driven UI automation framework for the **ParaBank** banking web application, upgraded from an existing Python + Playwright + Pytest-BDD + Page Object Model project to use **Excel**, **XAMPP MySQL**, and **Redis** as real test data sources, **Allure** for professional reporting, a **single-browser sequential execution lifecycle**, and **GitHub Actions CI**.

---

## Table of Contents

1. [Project Description & Objectives](#1-project-description--objectives)
2. [Target Application (ParaBank)](#2-target-application-parabank)
3. [Technologies Used](#3-technologies-used)
4. [Existing Project Architecture & Upgrade Summary](#4-existing-project-architecture--upgrade-summary)
5. [BDD & Page Object Model (POM)](#5-bdd--page-object-model-pom)
6. [Folder Structure](#6-folder-structure)
7. [Environment, Python & Playwright Setup](#7-environment-python--playwright-setup)
8. [Test Execution (Sequential & Single-Browser Lifecycle)](#8-test-execution-sequential--single-browser-lifecycle)
9. [Excel Integration (`OpenPyXL`)](#9-excel-integration-openpyxl)
10. [XAMPP MySQL Setup & Integration (`PyMySQL`)](#10-xampp-mysql-setup--integration-pymysql)
11. [Redis Setup & Integration (`redis-py`)](#11-redis-setup--integration-redis-py)
12. [Common Data Manager & JSON Data Migration](#12-common-data-manager--json-data-migration)
13. [Allure Reporting & Attachments](#13-allure-reporting--attachments)
14. [GitHub Management & GitHub Actions CI](#14-github-management--github-actions-ci)
15. [Troubleshooting](#15-troubleshooting)
16. [Project Limitations](#16-project-limitations)
17. [Test Execution Results](#17-test-execution-results)

---

## 1. Project Description & Objectives

This individual BS Software Engineering Software Testing project automates 11 core banking modules (47 unique BDD scenarios) on the ParaBank website.

**Core Objectives:**
- Preserve the existing **Behavior-Driven Development (BDD)** feature files and **Page Object Model (POM)** layer.
- Remove legacy `smoke`, `sanity`, and `regression` classifications and organize tests strictly by application feature.
- Replace JSON test-data storage with three genuine, live data sources: **Excel**, **MySQL (XAMPP locally / MySQL 8 in CI)**, and **Redis**.
- Replace the old `pytest-html` dashboard with **Allure Reporting** (feature summaries, scenario details, step breakdowns, failure diagnostics, screenshots, and console logs).
- Execute all tests **sequentially using a single browser instance** that opens once at the start of the suite and closes only after the final test completes.
- Automate execution and artifact collection via **GitHub Actions CI**.

---

## 2. Target Application (ParaBank)

- **URL:** [https://parabank.parasoft.com/parabank/index.htm](https://parabank.parasoft.com/parabank/index.htm)
- **Automated Feature Modules (`TS_01` – `TS_11`, 47 Test Cases):**
  1. **Registration** (`TS_01`, 5 cases)
  2. **Login** (`TS_02`, 2 cases)
  3. **Open New Account** (`TS_03`, 2 cases)
  4. **Accounts Overview** (`TS_04`, 1 case)
  5. **Fund Transfer** (`TS_05`, 5 cases)
  6. **Bill Pay** (`TS_06`, 4 cases)
  7. **Find Transactions** (`TS_07`, 6 cases)
  8. **Update Contact Info** (`TS_08`, 6 cases)
  9. **Request Loan** (`TS_09`, 6 cases)
  10. **Forgot Login Info** (`TS_10`, 3 cases)
  11. **Customer Care** (`TS_11`, 7 cases)

---

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| **Python 3.14 / 3.12** | Core programming language |
| **Playwright** | Browser automation with smart auto-waiting |
| **Pytest** | Test runner, fixtures, hooks, and sequential ordering |
| **Pytest-BDD** | Gherkin `.feature` execution and step binding |
| **Page Object Model (POM)** | Reusable page classes isolating locators from steps |
| **OpenPyXL** | Reading structured test datasets from `data/test_data.xlsx` |
| **PyMySQL + XAMPP MySQL** | Reading/storing structured test cases in `parabank_automation_db` |
| **redis-py + Redis 8.x** | Real key-value storage for dynamic session state & reusable values |
| **python-dotenv** | Environment-specific `.env` configuration |
| **Allure (`allure-pytest`)** | Interactive test reporting, diagnostics, and failure attachments |
| **GitHub Actions** | Continuous Integration with MySQL 8.0 and Redis 7 services |

---

## 4. Existing Project Architecture & Upgrade Summary

Rather than rewriting the project from scratch, the original architecture was preserved and upgraded:
- **Preserved:** All 11 `features/TS_*.feature` modules, `tests/test_bdd.py`, `features/steps/bdd_steps.py`, all 11 Page Object classes in `pages/`, `pages/base_page.py`, `utilities/random_generator.py`, and `.vscode/settings.json`.
- **Removed:** `@smoke`, `@sanity`, `@regression` tags/markers/logic, duplicated standalone `TC_0X_001` scenarios in `.feature` files, redundant non-BDD `tests/test_*.py` duplicates, `pytest-html`, `utilities/report_builder.py`, `utilities/json_reader.py`, and `test_data/*.json`.
- **Added:** `data_sources/` (`ExcelManager`, `MySQLManager`, `RedisManager`), `utilities/data_manager.py`, `utilities/config.py`, `data/test_data.xlsx`, `data/sql/schema.sql`, `data/sql/seed_data.sql`, Allure reporting hooks, `.env.example`, `.gitignore`, and `.github/workflows/tests.yml`.

---

## 5. BDD & Page Object Model (POM)

### Execution Flow
```text
Feature File (features/*.feature)
   ↓
Step Definitions (features/steps/bdd_steps.py)
   ↓
Unified Data Manager (utilities/data_manager.py → Excel / MySQL / Redis)
   ↓
Page Objects (pages/*.py → BasePage)
   ↓
Playwright Single Browser Session (conftest.py)
   ↓
Allure Results + Failure Screenshots (allure-results/, screenshots/)
```

- **BDD Layer:** Each `.feature` file uses plain-English `Given / When / Then` steps and `Scenario Outline` tables keyed by `tc_id` (`TC_01_001` – `TC_11_007`).
- **POM Layer:** `pages/base_page.py` provides shared navigation, form filling, clicking, visibility checks, and screenshot helpers. Each page object encapsulates only its own CSS locators and domain actions.

---

## 6. Folder Structure

```text
ParaBankAutomationTesting_BDD/
├── .github/
│   └── workflows/
│       └── tests.yml               # GitHub Actions CI (MySQL + Redis + Allure)
├── data/
│   ├── test_data.xlsx              # Excel workbook (6 feature worksheets)
│   └── sql/
│       ├── schema.sql              # MySQL database & table definitions
│       └── seed_data.sql           # Initial MySQL test datasets (25 test cases)
├── data_sources/
│   ├── __init__.py
│   ├── excel_manager.py            # OpenPyXL reader
│   ├── mysql_manager.py            # PyMySQL parameterized query manager
│   └── redis_manager.py            # Real Redis key-value manager
├── features/
│   ├── TS_01_registration.feature  # ... through TS_11_customer_care.feature
│   └── steps/
│       └── bdd_steps.py            # Step definitions wired to DataManager & POM
├── pages/
│   ├── base_page.py                # Shared Playwright wrapper methods
│   └── ...                         # 11 ParaBank Page Object classes
├── tests/
│   └── test_bdd.py                 # Pytest-BDD scenario collector
├── utilities/
│   ├── config.py                   # .env & environment variable loader
│   ├── data_manager.py             # Unified Excel + MySQL + Redis interface
│   ├── random_generator.py         # Unique username suffix generator
│   └── session_store.py            # Redis-backed session credential/profile store
├── allure-results/                 # Generated Allure JSON & attachments (gitignored)
├── allure-report/                  # Generated Allure static HTML report (gitignored)
├── screenshots/                    # Failure screenshots (gitignored)
├── conftest.py                     # Single-browser fixtures, state reset, Allure hooks
├── pytest.ini                      # Feature markers & sequential Allure options
├── requirements.txt                # Python dependencies
├── .env.example                    # Template environment configuration
├── .gitignore                      # Excludes .env, venv, reports, screenshots
├── PROJECT.md                      # Concise architecture overview
└── README.md                       # Complete framework documentation
```

---

## 7. Environment, Python & Playwright Setup

### 7.1 Python & Virtual Environment Setup
Ensure Python 3.12+ is installed:
```powershell
python --version
```
*(Optional)* Create and activate a fresh virtual environment:
```powershell
python -m venv .venv
.venv\Scripts\activate
```

### 7.2 Install Dependencies
```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 7.3 Install Playwright Browsers
```powershell
playwright install chromium
```
*(On Linux CI, use `playwright install --with-deps chromium`.)*

### 7.4 Environment Variables (`.env`)
Copy `.env.example` to `.env` (never commit `.env` to GitHub):
```powershell
Copy-Item .env.example .env
```
Update `.env` with your local credentials:
```ini
BASE_URL=https://parabank.parasoft.com/parabank
BROWSER=chromium
HEADLESS=false
SLOW_MO=200
PARABANK_ENV=QA

EXCEL_FILE_PATH=data/test_data.xlsx

DB_HOST=127.0.0.1
DB_PORT=3306
DB_NAME=parabank_automation_db
DB_USER=root
DB_PASSWORD=your_mysql_password_here

REDIS_HOST=127.0.0.1
REDIS_PORT=6379
REDIS_DB=0
REDIS_PASSWORD=

ALLURE_RESULTS_DIR=allure-results
SCREENSHOTS_DIR=screenshots
```

---

## 8. Test Execution (Sequential & Single-Browser Lifecycle)

### 8.1 Single-Browser Lifecycle Design
In `conftest.py`, `playwright_instance`, `browser`, `context`, and `page` all use `@pytest.fixture(scope="session")`:
```text
Start Pytest
   ↓
Launch 1 Browser + 1 Context + 1 Page (HEADLESS from .env)
   ↓
Execute TC_01_001 → ... → TC_11_007 sequentially (no pytest-xdist)
   ├── Unauthenticated features (TS_01, TS_02, TS_10): cookies/storage cleared & logged out
   ├── Authenticated features (TS_03–TS_09, TS_11): reuse or restore session via Redis
   └── On Failure: capture screenshot + console logs + diagnostics; continue next test
   ↓
Write Allure environment.properties & executor.json
   ↓
Close Browser Once & Close MySQL / Redis Connections
```

### 8.2 Execution Commands
Ensure **XAMPP MySQL** and **Redis** are running first, then run:

- **Complete test suite (all 47 BDD cases sequentially):**
  ```powershell
  python -m pytest
  ```
- **Specific feature (using feature markers):**
  ```powershell
  python -m pytest -m registration
  python -m pytest -m login
  python -m pytest -m fund_transfer
  python -m pytest -m bill_pay
  ```
- **Specific test case / scenario:**
  ```powershell
  python -m pytest -k "TC_01_001"
  python -m pytest -k "TC_01_001 or TC_02_001"
  ```
- **Headless override locally:**
  ```powershell
  $env:HEADLESS="true"; python -m pytest
  ```

---

## 9. Excel Integration (`OpenPyXL`)

`data_sources/excel_manager.py` uses **OpenPyXL** in read-only mode to load [data/test_data.xlsx](data/test_data.xlsx).

**Worksheets & Cases (22 Test Cases):**
| Worksheet | Test Case IDs | Data Stored |
|---|---|---|
| `login` | `TC_02_001`, `TC_02_003` | Login test metadata, empty credentials, expected errors |
| `open_account` | `TC_03_001`, `TC_03_002` | `account_type` (`SAVINGS`, `CHECKING`) |
| `accounts_overview` | `TC_04_001` | Account overview validation metadata |
| `fund_transfer` | `TC_05_001` – `TC_05_005` | Transfer `amount`, `excess_offset`, bug IDs |
| `find_transactions` | `TC_07_001` – `TC_07_006` | `transaction_id`, `transaction_date`, `from_date`, `to_date`, `amount` |
| `request_loan` | `TC_09_001` – `TC_09_006` | `loan_amount`, `down_payment` |

*(Open `data/test_data.xlsx` in Microsoft Excel to inspect or edit rows directly.)*

---

## 10. XAMPP MySQL Setup & Integration (`PyMySQL`)

This framework uses **PyMySQL** (pure Python, parameterized `%s` queries to prevent SQL injection) connected to your local **XAMPP MySQL / MariaDB** server.

### 10.1 XAMPP & phpMyAdmin Setup Steps
1. **Open XAMPP Control Panel** from the Windows Start menu.
2. **Start MySQL** (and **Apache** if you want phpMyAdmin) by clicking **Start**.
3. **Open phpMyAdmin:** Click **Admin** beside MySQL (or visit `http://localhost/phpmyadmin`).
4. **Create Database & Tables:**
   - Either open the **Import** tab in phpMyAdmin and import `data/sql/schema.sql` followed by `data/sql/seed_data.sql`, **OR** run via terminal:
     ```powershell
     Get-Content "data\sql\schema.sql" -Raw | & "C:\xampp\mysql\bin\mysql.exe" -h 127.0.0.1 -P 3306 -u root -p
     Get-Content "data\sql\seed_data.sql" -Raw | & "C:\xampp\mysql\bin\mysql.exe" -h 127.0.0.1 -P 3306 -u root -p
     ```
5. **Configure `.env`:** Set `DB_HOST`, `DB_PORT`, `DB_NAME=parabank_automation_db`, `DB_USER`, and `DB_PASSWORD`.
6. **Verify Python Connectivity:**
   ```powershell
   python -c "from data_sources.mysql_manager import MySQLManager; m=MySQLManager(); print(m.get_test_case('TC_01_001')); m.close()"
   ```

### 10.2 MySQL Schema (`parabank_automation_db`, 25 Test Cases)
- `registration_cases` (`TC_01_001` – `TC_01_005`)
- `bill_pay_cases` (`TC_06_001` – `TC_06_004`)
- `update_profile_cases` (`TC_08_001` – `TC_08_006`)
- `forgot_login_cases` (`TC_10_001` – `TC_10_003`)
- `customer_care_cases` (`TC_11_001` – `TC_11_007`)

---

## 11. Redis Setup & Integration (`redis-py`)

Official Redis targets Linux rather than native Windows. For a **Windows 11 (8 GB RAM)** machine without heavy Docker Desktop overhead, this project uses portable **Redis for Windows (`taizod1024.redis-windows-fork`, Redis 8.10.3)** locally and the official `redis:7-alpine` service in GitHub Actions.

### 11.1 Local Redis Installation & Startup
- **One-time install:**
  ```powershell
  winget install --id taizod1024.redis-windows-fork --exact --accept-source-agreements --accept-package-agreements
  ```
- **Start Redis in a PowerShell terminal (keep open during testing):**
  ```powershell
  redis-server --bind 127.0.0.1 --port 6379 --save ""
  ```
- **Verify Python Connectivity:**
  ```powershell
  python -c "from data_sources.redis_manager import RedisManager; r=RedisManager(); r.connect(); r.set_value('ping_test','ok'); print(r.get_value('ping_test')); r.close()"
  ```

### 11.2 How Redis Is Used During Live UI Execution
- `utilities/session_store.py` delegates to `RedisManager` (`parabank:session:*`):
  - `TC_01_001` writes the newly registered dynamic `username`, `password`, and profile fields to Redis.
  - `TC_02_001` reads those dynamic credentials from Redis to log in.
  - `TS_03`–`TS_09` & `TS_11` restore/reuse authenticated credentials and newly created account IDs from Redis.
  - `TC_08_001` syncs updated contact info back to Redis so `TC_10_001` (Forgot Login Info) looks up the current address/city.
  - `reusable:*` keys store shared assertion constants (e.g., `reusable:expected_registration_success`, `reusable:customer_care_success_keyword`).

---

## 12. Common Data Manager & JSON Data Migration

`utilities/data_manager.py` provides a unified interface:
- `get_excel_data(tc_id)`
- `get_mysql_data(tc_id)`
- `get_redis_data(key, default=None)`
- `set_redis_data(key, value, ttl=None)`
- `get_test_data(tc_id)` (routes `TS_01/06/08/10/11` to MySQL and `TS_02/03/04/05/07/09` to Excel, enriched with Redis dynamic/reusable values)

### JSON Migration Summary
| Previous JSON File(s) | Migration Action |
|---|---|
| `TC_01_001..005.json`, `bill_pay_data.json`, `update_profile_data.json`, `TC_10_001..003.json`, `TC_11_001..007.json` | Moved to **MySQL** (`parabank_automation_db`) and JSON files deleted |
| `login/TC_02_003.json`, `TC_03_001..002.json`, `TC_04_001.json`, `TC_05_001..005.json`, `find_transactions_data.json`, `request_loan_data.json` | Moved to **Excel** (`data/test_data.xlsx`) and JSON files deleted |
| Dynamic runtime credentials & reusable constants | Moved to **Redis** (`RedisManager` / `SessionStore`) |
| `utilities/json_reader.py` | Removed |
| `.vscode/settings.json` | Preserved (IDE tool configuration, not test data) |

---

## 13. Allure Reporting & Attachments

Every `python -m pytest` run clears and populates `allure-results/` (`--alluredir=allure-results --clean-alluredir` in `pytest.ini`).

### 13.1 Allure Features Configured
- **Hierarchy:** Parent Suite (`ParaBank Web Application`), Suite (`ParaBank BDD Automation Suite`), Feature (`Registration`, `Login`, ..., `Customer Care`), Story (BDD scenario name).
- **Test Details:** Meaningful title (`TC_XX_XXX — Description`), severity (`CRITICAL` / `NORMAL` / `MINOR`), data-source tags (`source:Excel`, `source:MySQL`, `source:Excel + Redis`), and tracked bug tags (`bug:BUG_*`).
- **Steps & Attachments:** `allure.step` blocks for navigation, form submission, and verification; sanitized JSON test-input attachment; browser console/pageerror logs; and for failures: full-page PNG screenshot + structured Failure Analysis summary (failing step, expected vs. actual, page URL, data source, bug ID).
- **Environment & Executor:** `environment.properties` and `executor.json` generated at session finish.

### 13.2 Viewing Allure Reports
- **Interactive server (opens in browser):**
  ```powershell
  cmd /c allure serve allure-results
  ```
- **Generate static HTML report (with optional history trend):**
  ```powershell
  if (Test-Path "allure-report\history") { Copy-Item -Recurse -Force "allure-report\history" "allure-results\history" }
  cmd /c allure generate allure-results --clean -o allure-report
  cmd /c allure open allure-report
  ```

---

## 14. GitHub Management & GitHub Actions CI

### 14.1 Recommended Git Workflow (Individual Project)
- `.gitignore` excludes `.env`, `venv/`, `__pycache__/`, `allure-results/`, `allure-report/`, and `screenshots/*.png`.
- Suggested branches: `main` (stable), `development` (integration), and focused feature branches such as `feature/data-integration` or `feature/allure-reporting`.
- Initialize & push if not yet linked to GitHub:
  ```powershell
  git init
  git add .
  git commit -m "Upgrade ParaBank BDD framework with Excel, MySQL, Redis, Allure, and CI"
  ```

### 14.2 GitHub Actions CI (`.github/workflows/tests.yml`)
- Triggers on `push` (`main`, `development`), `pull_request` (`main`), and manual `workflow_dispatch`.
- Spins up isolated **MySQL 8.0** and **Redis 7** Docker services inside GitHub Actions (never connects to your local XAMPP).
- Seeds `schema.sql` and `seed_data.sql`, installs Playwright Chromium, runs `pytest` sequentially in headless mode (`HEADLESS=true`), and uploads `allure-results` and `failure-screenshots` artifacts (`if: always()`).
- To inspect CI results: open **GitHub → Actions → select workflow run → download `allure-results` artifact**, then run `cmd /c allure serve <unzipped-folder>`.

---

## 15. Troubleshooting

- **`JAVA_HOME is not set` when running `allure`:**
  Set `JAVA_HOME` to a Java 17+ JRE/JDK (or restart VS Code after setting it in User Environment Variables):
  ```powershell
  $env:JAVA_HOME="C:\Program Files\Gephi-0.11.2\jre-x64\jdk-17.0.19+10-jre"
  cmd /c allure serve allure-results
  ```
- **`allure.ps1 cannot be loaded because running scripts is disabled`:**
  Use `cmd /c allure ...` instead of `allure ...` in PowerShell.
- **`Unable to connect to MySQL`:**
  Confirm **MySQL** is started (`Running`, port `3306`) in XAMPP Control Panel and `.env` matches your `DB_USER` / `DB_PASSWORD`.
- **`Unable to connect to Redis`:**
  Confirm `redis-server --bind 127.0.0.1 --port 6379 --save ""` is running in a terminal.
- **`Bind: Address already in use` starting Redis:**
  A Redis server instance is already running on port `6379` — no need to launch another one.

---

## 16. Project Limitations

- Tests run against the public **ParaBank** demo server (`parabank.parasoft.com`), whose uptime, latency, and database resets are external to this repository.
- Several test cases (`TC_01_003`–`005`, `TC_05_003`–`005`, `TC_06_002`, `TC_08_003`–`006`, `TC_11_003`–`007`) are intentionally designed to expose real ParaBank input-validation bugs (`BUG_REG_*`, `BUG_FT_*`, `BUG_BP_*`, `BUG_UP_*`, `BUG_CC_*`), so those tests report **Failed** in Allure when ParaBank accepts invalid input.
- Because `TC_02_001` and authenticated suites rely on a fresh user created in `TC_01_001`, running authenticated suites standalone requires either valid `session:*` keys already in Redis or setting `PARABANK_USERNAME` / `PARABANK_PASSWORD`.

---

## 17. Test Execution Results

- **Suite Collection Verification:** `python -m pytest --collect-only -q` collects **47 unique BDD scenarios** across 11 ParaBank features with zero warnings or duplicates.
- **Verified Smoke Run (MySQL + Redis + Excel + Allure):** `TC_01_001`, `TC_02_001`, and `TC_02_003` passed sequentially in a single headless Chromium session (`3 passed in 65.48s`), generating Allure results and HTML report (`allure-report`).
- **Full 47-Scenario Validation:** Run `python -m pytest` locally (with XAMPP MySQL and Redis active) and open the generated dashboard via `cmd /c allure serve allure-results` to inspect complete pass/fail percentages, feature breakdowns, and failure screenshots.
