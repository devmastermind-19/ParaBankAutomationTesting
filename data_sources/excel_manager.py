"""
excel_manager.py - Excel Test Data Source Manager (OpenPyXL)
============================================================
Reads structured test datasets from `data/test_data.xlsx` and returns
normalized dictionaries for BDD step execution and Allure reporting.
"""

from pathlib import Path
from typing import Any, Dict, List, Optional

from openpyxl import load_workbook

from utilities.config import Config


METADATA_COLUMNS = {
    "test_case_id",
    "test_case_description",
    "expected_result",
    "bug_id",
}


class ExcelManager:
    """Manages reading test case datasets from an Excel workbook using OpenPyXL."""

    def __init__(self, file_path: Optional[str] = None):
        self.file_path = Path(file_path or Config.EXCEL_FILE_PATH)

    def _open_workbook(self):
        if not self.file_path.exists():
            raise FileNotFoundError(
                f"Excel test data file not found at: {self.file_path}"
            )
        return load_workbook(filename=self.file_path, data_only=True, read_only=True)

    @staticmethod
    def _clean_cell_value(value: Any) -> Any:
        """Convert None cells to empty string and preserve primitive values cleanly."""
        if value is None:
            return ""
        if isinstance(value, str):
            return value.strip()
        return value

    def get_sheet_names(self) -> List[str]:
        """Return all worksheet names present in the Excel workbook."""
        wb = self._open_workbook()
        try:
            return list(wb.sheetnames)
        finally:
            wb.close()

    def read_sheet(self, sheet_name: str) -> List[Dict[str, Any]]:
        """Read all non-empty rows from a worksheet into a list of dictionaries."""
        wb = self._open_workbook()
        try:
            if sheet_name not in wb.sheetnames:
                raise ValueError(
                    f"Worksheet '{sheet_name}' does not exist in {self.file_path}. "
                    f"Available sheets: {wb.sheetnames}"
                )
            sheet = wb[sheet_name]
            rows_iter = sheet.iter_rows(values_only=True)
            headers = next(rows_iter, None)
            if not headers:
                return []

            normalized_headers = [
                str(header).strip() if header is not None else ""
                for header in headers
            ]

            records: List[Dict[str, Any]] = []
            for raw_row in rows_iter:
                if raw_row is None or all(cell is None or str(cell).strip() == "" for cell in raw_row):
                    continue
                row_dict: Dict[str, Any] = {}
                for idx, header in enumerate(normalized_headers):
                    if not header:
                        continue
                    cell_val = raw_row[idx] if idx < len(raw_row) else None
                    row_dict[header] = self._clean_cell_value(cell_val)
                records.append(row_dict)
            return records
        finally:
            wb.close()

    def get_test_case(
        self, test_case_id: str, sheet_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Retrieve a single test case record by TC_XX_XXX ID and shape it into
        the standard test payload format used by BDD steps.
        """
        target_id = str(test_case_id).strip()
        sheets_to_search = [sheet_name] if sheet_name else self.get_sheet_names()

        for candidate_sheet in sheets_to_search:
            for row in self.read_sheet(candidate_sheet):
                if str(row.get("test_case_id", "")).strip() == target_id:
                    test_data = {
                        key: value
                        for key, value in row.items()
                        if key not in METADATA_COLUMNS
                    }
                    # Remove optional blank search keys in find_transactions so only
                    # the active search criterion for that scenario remains present.
                    if candidate_sheet == "find_transactions":
                        test_data = {
                            k: v for k, v in test_data.items() if str(v) != ""
                        }
                    return {
                        "test_case_id": target_id,
                        "feature": candidate_sheet,
                        "test_case_description": str(row.get("test_case_description", "")),
                        "expected_result": str(row.get("expected_result", "PASS")),
                        "bug_id": str(row.get("bug_id", "")),
                        "data_source": "Excel",
                        "test_data": test_data,
                    }

        raise KeyError(
            f"Test case '{target_id}' was not found in Excel workbook '{self.file_path}'."
        )
