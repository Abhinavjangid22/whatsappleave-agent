import logging
import os
from typing import Optional

from twilio.rest import Client

from services.leave_parser import LeaveRequest
from services.policy_checker import PolicyResult

logger = logging.getLogger(__name__)


class WhatsAppService:
    """Twilio WhatsApp messaging helper."""

    def __init__(self):
        self.account_sid = os.getenv("TWILIO_ACCOUNT_SID")
        self.auth_token = os.getenv("TWILIO_AUTH_TOKEN")
        self.twilio_phone_number = os.getenv("TWILIO_PHONE_NUMBER")
        self.client = (
            Client(self.account_sid, self.auth_token)
            if self.account_sid and self.auth_token
            else None
        )

    def build_leave_response(self, leave_request: LeaveRequest, policy_result: PolicyResult) -> str:
        return (
            f"LeaveFlow-AI Update\n\n"
            f"Employee: {leave_request.employee_name}\n"
            f"Leave Type: {leave_request.leave_type.title()}\n"
            f"Dates: {leave_request.start_date} to {leave_request.end_date}\n"
            f"Status: {policy_result.status}\n"
            f"Message: {policy_result.message}"
        )

    def send_message(self, to_number: str, message: str) -> Optional[str]:
        """Optional outbound message sender for dashboard/admin workflows."""
        if not self.client or not self.twilio_phone_number:
            logger.warning("Twilio credentials are not configured. Message not sent.")
            return None

        sent_message = self.client.messages.create(
            from_=self.twilio_phone_number,
            body=message,
            to=to_number,
        )
        logger.info("WhatsApp message sent with SID=%s", sent_message.sid)
        return sent_message.sid
