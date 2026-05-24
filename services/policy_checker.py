import logging
from dataclasses import asdict, dataclass
from datetime import date
from typing import Dict

from services.leave_parser import LeaveRequest

logger = logging.getLogger(__name__)


@dataclass
class PolicyResult:
    status: str
    message: str
    requested_days: int
    available_balance: int

    def to_dict(self):
        return asdict(self)


class LeavePolicyChecker:
    """Simple policy engine. Replace in-memory balances with HRMS data in production."""

    DEFAULT_BALANCES: Dict[str, int] = {
        "sick": 6,
        "casual": 8,
        "annual": 18,
        "unpaid": 365,
        "maternity": 180,
        "paternity": 15,
        "other": 0,
    }

    def evaluate(self, leave_request: LeaveRequest, employee_id: str = "default") -> PolicyResult:
        requested_days = self._calculate_days(leave_request.start_date, leave_request.end_date)
        available_balance = self.DEFAULT_BALANCES.get(leave_request.leave_type, 0)

        if requested_days <= 0:
            return PolicyResult("Rejected", "Invalid leave duration.", requested_days, available_balance)

        if leave_request.leave_type == "other":
            return PolicyResult(
                "Pending Review",
                "Leave type was unclear and has been forwarded for HR review.",
                requested_days,
                available_balance,
            )

        if requested_days > available_balance:
            return PolicyResult(
                "Rejected",
                f"Requested {requested_days} day(s), but only {available_balance} day(s) are available.",
                requested_days,
                available_balance,
            )

        logger.info("Leave approved for employee_id=%s", employee_id)
        return PolicyResult(
            "Approved",
            f"Your {leave_request.leave_type} leave is approved for {requested_days} day(s).",
            requested_days,
            available_balance,
        )

    def _calculate_days(self, start_date: str, end_date: str) -> int:
        start = date.fromisoformat(start_date)
        end = date.fromisoformat(end_date)
        return (end - start).days + 1
