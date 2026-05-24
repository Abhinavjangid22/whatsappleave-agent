import logging
import os
from datetime import datetime
from typing import Dict

import gspread
from oauth2client.service_account import ServiceAccountCredentials

logger = logging.getLogger(__name__)


class GoogleSheetService:
    """Google Sheets writer for leave request records."""

    HEADERS = [
        "Timestamp",
        "Employee",
        "Phone",
        "Leave Type",
        "Start Date",
        "End Date",
        "Status",
        "Reason",
        "Policy Message",
    ]

    def __init__(self):
        self.sheet_name = os.getenv("GOOGLE_SHEET_NAME", "LeaveFlow-AI Requests")
        self.credentials_file = os.getenv("GOOGLE_CREDENTIALS_FILE", "google_credentials.json")
        self.enabled = os.getenv("ENABLE_GOOGLE_SHEETS", "true").lower() == "true"

    def append_leave_request(self, leave_data: Dict[str, str]) -> None:
        if not self.enabled:
            logger.info("Google Sheets disabled. Would append: %s", leave_data)
            return

        try:
            worksheet = self._get_worksheet()
            self._ensure_headers(worksheet)
            worksheet.append_row(
                [
                    datetime.utcnow().isoformat(timespec="seconds"),
                    leave_data.get("employee", ""),
                    leave_data.get("phone", ""),
                    leave_data.get("leave_type", ""),
                    leave_data.get("start_date", ""),
                    leave_data.get("end_date", ""),
                    leave_data.get("status", ""),
                    leave_data.get("reason", ""),
                    leave_data.get("policy_message", ""),
                ]
            )
            logger.info("Leave request appended to Google Sheet: %s", self.sheet_name)
        except Exception:
            logger.exception("Failed to append leave request to Google Sheets.")
            raise

    def _get_worksheet(self):
        scope = [
            "https://spreadsheets.google.com/feeds",
            "https://www.googleapis.com/auth/drive",
        ]
        credentials = ServiceAccountCredentials.from_json_keyfile_name(
            self.credentials_file,
            scope,
        )
        client = gspread.authorize(credentials)
        sheet = client.open(self.sheet_name)
        return sheet.sheet1

    def _ensure_headers(self, worksheet) -> None:
        existing = worksheet.row_values(1)
        if existing != self.HEADERS:
            worksheet.update("A1:I1", [self.HEADERS])
