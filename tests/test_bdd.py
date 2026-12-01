import os

from pytest_bdd import scenarios

from features.steps.bdd_steps import *  # noqa: F401,F403

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FEATURE_DIR = os.path.join(BASE_DIR, "features")
scenarios(os.path.join(FEATURE_DIR, "TS_01_registration.feature"))
scenarios(os.path.join(FEATURE_DIR, "TS_02_login.feature"))
scenarios(os.path.join(FEATURE_DIR, "TS_03_open_new_account.feature"))
scenarios(os.path.join(FEATURE_DIR, "TS_04_accounts_overview.feature"))
scenarios(os.path.join(FEATURE_DIR, "TS_05_fund_transfer.feature"))
scenarios(os.path.join(FEATURE_DIR, "TS_06_bill_pay.feature"))
scenarios(os.path.join(FEATURE_DIR, "TS_07_find_transactions.feature"))
scenarios(os.path.join(FEATURE_DIR, "TS_08_update_contact_info.feature"))
scenarios(os.path.join(FEATURE_DIR, "TS_09_request_loan.feature"))
scenarios(os.path.join(FEATURE_DIR, "TS_10_forgot_login_info.feature"))
scenarios(os.path.join(FEATURE_DIR, "TS_11_customer_care.feature"))
