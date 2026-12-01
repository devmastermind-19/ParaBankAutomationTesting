# Project Overview

This project is a Python-based UI automation framework for the **ParaBank** web application (`https://parabank.parasoft.com/parabank/index.htm`). It uses **Playwright** for browser automation, **Pytest** as the sequential test runner, **Pytest-BDD** for Behavior-Driven Development, **Page Object Model (POM)** for UI maintainability, **Excel / MySQL (XAMPP) / Redis** for test data management, and **Allure** for interactive reporting.

## Tech Stack

- Python 3.12+
- Playwright (single shared browser session, sequential execution)
- Pytest & Pytest-BDD
- Page Object Model (POM)
- OpenPyXL (`data/test_data.xlsx`)
- PyMySQL (`parabank_automation_db` on XAMPP MySQL locally / MySQL 8.0 in CI)
- redis-py (Redis 8.x locally / Redis 7 in CI)
- Allure Reporting (`allure-pytest`) & failure screenshots

## Architecture Flow

```text
Feature File (features/*.feature)
   ↓
Step Definitions (features/steps/bdd_steps.py)
   ↓
DataManager (utilities/data_manager.py → Excel / MySQL / Redis)
   ↓
Page Objects (pages/*.py)
   ↓
Playwright Single Browser Session (conftest.py)
   ↓
Allure Results & Failure Screenshots (allure-results/, screenshots/)
```

## Quick Start

1. Start **MySQL** in XAMPP Control Panel and ensure `parabank_automation_db` is seeded (`data/sql/schema.sql`, `data/sql/seed_data.sql`).
2. Start Redis in a separate terminal:
   ```powershell
   redis-server --bind 127.0.0.1 --port 6379 --save ""
   ```
3. Run the full sequential BDD suite:
   ```powershell
   python -m pytest
   ```
4. View the Allure report:
   ```powershell
   cmd /c allure serve allure-results
   ```

For full setup, architecture, troubleshooting, and CI documentation, see [README.md](README.md).
