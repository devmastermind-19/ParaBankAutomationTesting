"""
mysql_manager.py - MySQL Database Manager (PyMySQL)
===================================================
Connects to XAMPP MySQL locally (or MySQL service in CI) using environment
configuration and parameterized queries to prevent SQL injection.
"""

from typing import Any, Dict, List, Optional, Tuple

import pymysql
from pymysql.cursors import DictCursor

from utilities.config import Config


METADATA_COLUMNS = {
    "test_case_id",
    "test_case_description",
    "expected_result",
    "bug_id",
    "created_at",
}

SERIES_TO_TABLE = {
    "01": "registration_cases",
    "06": "bill_pay_cases",
    "08": "update_profile_cases",
    "10": "forgot_login_cases",
    "11": "customer_care_cases",
}


class MySQLManager:
    """Manages MySQL connections and parameterized CRUD queries via PyMySQL."""

    def __init__(
        self,
        host: Optional[str] = None,
        port: Optional[int] = None,
        database: Optional[str] = None,
        user: Optional[str] = None,
        password: Optional[str] = None,
    ):
        self.host = host or Config.DB_HOST
        self.port = int(port or Config.DB_PORT)
        self.database = database or Config.DB_NAME
        self.user = user or Config.DB_USER
        self.password = Config.DB_PASSWORD if password is None else password
        self._connection: Optional[pymysql.connections.Connection] = None

    def connect(self) -> pymysql.connections.Connection:
        """Open a PyMySQL connection if not already open."""
        if self._connection is not None and self._connection.open:
            return self._connection

        try:
            self._connection = pymysql.connect(
                host=self.host,
                port=self.port,
                user=self.user,
                password=self.password,
                database=self.database,
                charset="utf8mb4",
                cursorclass=DictCursor,
                autocommit=False,
                connect_timeout=10,
            )
            return self._connection
        except pymysql.MySQLError as exc:
            raise ConnectionError(
                f"Unable to connect to MySQL ({self.user}@{self.host}:{self.port}/{self.database}). "
                "Verify that XAMPP MySQL is running and `.env` credentials are valid. "
                f"Details: {exc}"
            ) from exc

    def close(self) -> None:
        """Close the active MySQL connection cleanly."""
        if self._connection is not None:
            try:
                if self._connection.open:
                    self._connection.close()
            finally:
                self._connection = None

    def execute_query(self, query: str, params: Optional[Tuple[Any, ...]] = None) -> int:
        """Execute an INSERT/UPDATE/DELETE statement using parameterized values."""
        conn = self.connect()
        try:
            with conn.cursor() as cursor:
                affected = cursor.execute(query, params)
            conn.commit()
            return affected
        except pymysql.MySQLError as exc:
            conn.rollback()
            raise RuntimeError(f"MySQL write query failed: {exc}") from exc

    def fetch_one(
        self, query: str, params: Optional[Tuple[Any, ...]] = None
    ) -> Optional[Dict[str, Any]]:
        """Execute a parameterized SELECT query and return a single row dictionary."""
        conn = self.connect()
        try:
            with conn.cursor() as cursor:
                cursor.execute(query, params)
                return cursor.fetchone()
        except pymysql.MySQLError as exc:
            raise RuntimeError(f"MySQL fetch_one failed: {exc}") from exc

    def fetch_all(
        self, query: str, params: Optional[Tuple[Any, ...]] = None
    ) -> List[Dict[str, Any]]:
        """Execute a parameterized SELECT query and return all matching row dicts."""
        conn = self.connect()
        try:
            with conn.cursor() as cursor:
                cursor.execute(query, params)
                return list(cursor.fetchall())
        except pymysql.MySQLError as exc:
            raise RuntimeError(f"MySQL fetch_all failed: {exc}") from exc

    def insert_record(self, table_name: str, record: Dict[str, Any]) -> int:
        """Insert a record dictionary into an allowlisted table using parameterized SQL."""
        if table_name not in SERIES_TO_TABLE.values():
            raise ValueError(f"Unsupported MySQL table: {table_name}")
        columns = list(record.keys())
        placeholders = ", ".join(["%s"] * len(columns))
        col_list = ", ".join(f"`{col}`" for col in columns)
        sql = f"INSERT INTO `{table_name}` ({col_list}) VALUES ({placeholders})"
        return self.execute_query(sql, tuple(record.values()))

    def update_record(
        self, table_name: str, test_case_id: str, updates: Dict[str, Any]
    ) -> int:
        """Update columns for a specific test_case_id using parameterized SQL."""
        if table_name not in SERIES_TO_TABLE.values():
            raise ValueError(f"Unsupported MySQL table: {table_name}")
        if not updates:
            return 0
        assignments = ", ".join(f"`{col}` = %s" for col in updates.keys())
        sql = f"UPDATE `{table_name}` SET {assignments} WHERE test_case_id = %s"
        params = tuple(updates.values()) + (test_case_id,)
        return self.execute_query(sql, params)

    def get_test_case(
        self, test_case_id: str, table_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """Fetch a test case by TC_XX_XXX ID and format it for BDD steps."""
        target_id = str(test_case_id).strip()
        resolved_table = table_name
        if not resolved_table:
            parts = target_id.split("_")
            series = parts[1] if len(parts) >= 2 else ""
            resolved_table = SERIES_TO_TABLE.get(series)

        if not resolved_table:
            raise KeyError(
                f"No MySQL table mapping exists for test case '{target_id}'."
            )

        sql = f"SELECT * FROM `{resolved_table}` WHERE test_case_id = %s"
        row = self.fetch_one(sql, (target_id,))
        if not row:
            raise KeyError(
                f"Test case '{target_id}' was not found in MySQL table '{resolved_table}'."
            )

        test_data = {
            key: ("" if value is None else str(value))
            for key, value in row.items()
            if key not in METADATA_COLUMNS
        }
        return {
            "test_case_id": target_id,
            "feature": resolved_table,
            "test_case_description": str(row.get("test_case_description", "")),
            "expected_result": str(row.get("expected_result", "PASS")),
            "bug_id": str(row.get("bug_id", "")),
            "data_source": "MySQL",
            "test_data": test_data,
        }
