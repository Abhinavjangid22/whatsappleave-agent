import logging
import re
from dataclasses import asdict, dataclass
from datetime import date, timedelta
from typing import Any, Dict, Optional

from services.ai_engine import AIEngine

logger = logging.getLogger(__name__)


@dataclass
class LeaveRequest:
    employee_name: str
    leave_type: str
    start_date: str
    end_date: str
    reason: str
    raw_message: str
    confidence: float = 0.0
    language: str = "unknown"

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class LeaveParser:
    """Hybrid AI + rule-based leave request parser."""

    LEAVE_TYPES = {
        "sick": ["sick", "ill", "fever", "medical", "doctor", "hospital"],
        "casual": ["casual", "personal", "family", "urgent work"],
        "annual": ["annual", "vacation", "holiday", "earned", "planned"],
        "unpaid": ["unpaid", "loss of pay", "lop"],
        "maternity": ["maternity"],
        "paternity": ["paternity"],
    }

    def __init__(self):
        self.ai_engine = AIEngine()

    def parse(self, message: str, sender_number: Optional[str] = None) -> LeaveRequest:
        if not message or not message.strip():
            raise ValueError("Message body is empty.")

        ai_result = self.ai_engine.extract_leave_details(message)
        rule_result = self._rule_based_parse(message)

        merged = {**rule_result, **{k: v for k, v in ai_result.items() if v}}

        start_date = merged.get("start_date") or date.today().isoformat()
        end_date = merged.get("end_date") or start_date

        leave_request = LeaveRequest(
            employee_name=merged.get("employee_name")
            or self._name_from_sender(sender_number)
            or "Unknown Employee",
            leave_type=self._normalize_leave_type(merged.get("leave_type")),
            start_date=start_date,
            end_date=end_date,
            reason=merged.get("reason") or self._infer_reason(message),
            raw_message=message,
            confidence=float(merged.get("confidence") or rule_result.get("confidence") or 0.65),
            language=merged.get("language") or "unknown",
        )

        self._validate(leave_request)
        logger.debug("Parsed leave request: %s", leave_request.to_dict())
        return leave_request

    def _rule_based_parse(self, message: str) -> Dict[str, Any]:
        text = message.lower()
        today = date.today()
        start = None
        end = None

        if "tomorrow" in text:
            start = today + timedelta(days=1)
            end = start
        elif "today" in text:
            start = today
            end = start
        elif "next monday" in text:
            start = self._next_weekday(today, 0)
            end = start

        duration_match = re.search(r"(?:for\s+)?(\d+)\s+(day|days)", text)
        if duration_match:
            days = int(duration_match.group(1))
            start = start or today
            end = start + timedelta(days=max(days - 1, 0))

        iso_dates = re.findall(r"\b\d{4}-\d{2}-\d{2}\b", text)
        if iso_dates:
            start = date.fromisoformat(iso_dates[0])
            end = date.fromisoformat(iso_dates[1]) if len(iso_dates) > 1 else start

        return {
            "leave_type": self._detect_leave_type(text),
            "start_date": start.isoformat() if start else None,
            "end_date": end.isoformat() if end else None,
            "reason": self._infer_reason(message),
            "confidence": 0.72,
        }

    def _detect_leave_type(self, text: str) -> str:
        for leave_type, keywords in self.LEAVE_TYPES.items():
            if any(keyword in text for keyword in keywords):
                return leave_type
        return "other"

    def _normalize_leave_type(self, leave_type: Optional[str]) -> str:
        normalized = (leave_type or "other").lower().strip()
        return normalized if normalized in self.LEAVE_TYPES or normalized == "other" else "other"

    def _infer_reason(self, message: str) -> str:
        reason_patterns = [r"because\s+(.+)", r"due to\s+(.+)", r"reason[:\-]\s*(.+)"]
        for pattern in reason_patterns:
            match = re.search(pattern, message, flags=re.IGNORECASE)
            if match:
                return match.group(1).strip()
        return message.strip()

    def _next_weekday(self, current: date, weekday: int) -> date:
        days_ahead = weekday - current.weekday()
        if days_ahead <= 0:
            days_ahead += 7
        return current + timedelta(days=days_ahead)

    def _name_from_sender(self, sender_number: Optional[str]) -> Optional[str]:
        if not sender_number:
            return None
        return f"Employee {sender_number[-4:]}"

    def _validate(self, leave_request: LeaveRequest) -> None:
        if leave_request.end_date < leave_request.start_date:
            raise ValueError("End date cannot be earlier than start date.")
        if not leave_request.reason:
            raise ValueError("Leave reason is required.")
