"""
data_manager.py - Central Unified Data Manager (Excel, MySQL, Redis)
====================================================================
Provides a single, clean interface for BDD step definitions and hooks to
retrieve test datasets from Excel, XAMPP/CI MySQL, and Redis without
coupling test logic to any specific storage backend.

DATA SOURCE DISTRIBUTION:
-------------------------
- MySQL (parabank_automation_db):
    - TS_01 Registration       (registration_cases)
    - TS_06 Bill Pay           (bill_pay_cases)
    - TS_08 Update Profile     (update_profile_cases)
    - TS_10 Forgot Login Info  (forgot_login_cases)
    - TS_11 Customer Care      (customer_care_cases)
- Excel (data/test_data.xlsx):
    - TS_02 Login              (login)
    - TS_03 Open New Account   (open_account)
    - TS_04 Accounts Overview  (accounts_overview)
    - TS_05 Fund Transfer      (fund_transfer)
    - TS_07 Find Transactions  (find_transactions)
    - TS_09 Request Loan       (request_loan)
- Redis (real Redis key-value store):
    - Dynamic runtime credentials & customer profile (`session:*`)
    - Newly opened account IDs (`session:latest_account_id`, etc.)
    - Reusable assertion constants & defaults (`reusable:*`)
"""

from typing import Any, Dict, Optional

from data_sources.excel_manager import ExcelManager
from data_sources.mysql_manager import MySQLManager
from data_sources.redis_manager import RedisManager


MYSQL_SERIES = {"01", "06", "08", "10", "11"}
EXCEL_SERIES = {"02", "03", "04", "05", "07", "09"}


class DataManager:
    """Unified coordinator over ExcelManager, MySQLManager, and RedisManager."""

    def __init__(
        self,
        excel_manager: Optional[ExcelManager] = None,
        mysql_manager: Optional[MySQLManager] = None,
        redis_manager: Optional[RedisManager] = None,
    ):
        self.excel = excel_manager or ExcelManager()
        self.mysql = mysql_manager or MySQLManager()
        self.redis = redis_manager or RedisManager()

    def get_excel_data(
        self, test_case_id: str, sheet_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """Retrieve a test case record from Excel."""
        return self.excel.get_test_case(test_case_id, sheet_name=sheet_name)

    def get_mysql_data(
        self, test_case_id: str, table_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """Retrieve a test case record from MySQL."""
        return self.mysql.get_test_case(test_case_id, table_name=table_name)

    def get_redis_data(self, key: str, default: Any = None) -> Any:
        """Retrieve a key-value entry from Redis."""
        return self.redis.get_value(key, default=default)

    def set_redis_data(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        """Store or update a key-value entry in Redis."""
        return self.redis.set_value(key, value, ttl=ttl)

    def delete_redis_data(self, key: str) -> int:
        """Delete a key from Redis."""
        return self.redis.delete_key(key)

    def seed_redis_defaults(self) -> Dict[str, Any]:
        """Populate reusable ParaBank test values in Redis."""
        return self.redis.seed_reusable_test_data()

    @staticmethod
    def get_data_source_for_tc(test_case_id: str) -> str:
        """Return the primary data source label for a given TC_XX_XXX ID."""
        parts = str(test_case_id or "").split("_")
        series = parts[1] if len(parts) >= 2 else ""
        if test_case_id in {"TC_02_001", "TC_10_001"}:
            base = "MySQL" if series in MYSQL_SERIES else "Excel"
            return f"{base} + Redis"
        if series in MYSQL_SERIES:
            return "MySQL"
        if series in EXCEL_SERIES:
            return "Excel"
        return "Redis"

    def get_test_data(self, test_case_id: str) -> Dict[str, Any]:
        """
        Route a TC_XX_XXX lookup to its designated backend (MySQL or Excel),
        automatically enriching dynamic session values from Redis where needed.
        """
        target_id = str(test_case_id).strip()
        parts = target_id.split("_")
        series = parts[1] if len(parts) >= 2 else ""

        if series in MYSQL_SERIES:
            payload = self.get_mysql_data(target_id)
        elif series in EXCEL_SERIES:
            payload = self.get_excel_data(target_id)
        else:
            raise KeyError(f"Unmapped test case series for '{target_id}'.")

        if target_id == "TC_02_001":
            payload["data_source"] = "Excel + Redis"
        elif target_id == "TC_10_001":
            payload["data_source"] = "MySQL + Redis"

        return payload

    def close(self) -> None:
        """Close underlying database and Redis connections."""
        try:
            self.mysql.close()
        except Exception:
            pass
        try:
            self.redis.close()
        except Exception:
            pass


_SHARED_DATA_MANAGER: Optional[DataManager] = None


def get_data_manager() -> DataManager:
    """Return a shared DataManager instance for the active test process."""
    global _SHARED_DATA_MANAGER
    if _SHARED_DATA_MANAGER is None:
        _SHARED_DATA_MANAGER = DataManager()
    return _SHARED_DATA_MANAGER
