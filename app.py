import logging
from typing import Any, Dict

from flask import Flask, jsonify, request
from twilio.twiml.messaging_response import MessagingResponse

from services.google_sheet import GoogleSheetService
from services.leave_parser import LeaveParser
from services.policy_checker import LeavePolicyChecker
from services.whatsapp import WhatsAppService
from utils.helpers import configure_logging, load_environment, validate_twilio_payload


load_environment()
configure_logging()

logger = logging.getLogger(__name__)

app = Flask(__name__)

leave_parser = LeaveParser()
policy_checker = LeavePolicyChecker()
sheet_service = GoogleSheetService()
whatsapp_service = WhatsAppService()


@app.get("/")
def health_check():
    return jsonify(
        {
            "service": "LeaveFlow-AI",
            "status": "running",
            "message": "AI WhatsApp Leave Application Agent is healthy.",
        }
    )


@app.post("/webhook")
def whatsapp_webhook():
    """Twilio calls this endpoint whenever a WhatsApp message is received."""
    payload: Dict[str, Any] = request.form.to_dict()
    logger.info("Incoming Twilio webhook payload keys: %s", list(payload.keys()))

    validation_error = validate_twilio_payload(payload)
    if validation_error:
        logger.warning("Invalid webhook payload: %s", validation_error)
        return jsonify({"error": validation_error}), 400

    message_body = payload.get("Body", "").strip()
    sender_number = payload.get("From", "")
    media_count = int(payload.get("NumMedia", "0") or 0)

    response = MessagingResponse()

    try:
        if media_count and payload.get("MediaContentType0", "").startswith("audio/"):
            response.message(
                "Voice note received. Voice transcription is ready to plug in, "
                "but this demo currently supports text leave requests."
            )
            return str(response), 200, {"Content-Type": "application/xml"}

        parsed_leave = leave_parser.parse(message_body, sender_number=sender_number)
        policy_result = policy_checker.evaluate(parsed_leave, employee_id=sender_number)

        row_payload = {
            "employee": parsed_leave.employee_name,
            "leave_type": parsed_leave.leave_type,
            "start_date": parsed_leave.start_date,
            "end_date": parsed_leave.end_date,
            "status": policy_result.status,
            "reason": parsed_leave.reason,
            "phone": sender_number,
            "policy_message": policy_result.message,
        }
        sheet_service.append_leave_request(row_payload)

        reply_text = whatsapp_service.build_leave_response(parsed_leave, policy_result)
        response.message(reply_text)

        logger.info(
            "Processed leave request for %s with status=%s",
            parsed_leave.employee_name,
            policy_result.status,
        )
        return str(response), 200, {"Content-Type": "application/xml"}

    except ValueError as exc:
        logger.exception("Validation failed while processing message.")
        response.message(
            "I could not read all leave details from your message. "
            "Please send: leave type, start date, end date/duration, and reason."
        )
        return str(response), 200, {"Content-Type": "application/xml"}

    except Exception:
        logger.exception("Unexpected error while processing WhatsApp leave request.")
        response.message(
            "Sorry, LeaveFlow-AI could not process your request right now. "
            "Please try again in a few minutes."
        )
        return str(response), 200, {"Content-Type": "application/xml"}


@app.post("/api/parse")
def parse_preview():
    """Dashboard-ready endpoint for testing parsing without Twilio."""
    data = request.get_json(silent=True) or {}
    message = data.get("message", "")

    if not message.strip():
        return jsonify({"error": "message is required"}), 400

    parsed_leave = leave_parser.parse(message)
    policy_result = policy_checker.evaluate(parsed_leave)

    return jsonify(
        {
            "parsed_leave": parsed_leave.to_dict(),
            "policy": policy_result.to_dict(),
        }
    )


@app.get("/api/policies")
def policies():
    """Expose leave balances for dashboard views."""
    return jsonify({"leave_balances": policy_checker.DEFAULT_BALANCES})


@app.get("/api/analytics")
def analytics():
    """Dashboard-ready analytics payload for portfolio demonstrations."""
    balances = policy_checker.DEFAULT_BALANCES
    return jsonify(
        {
            "supported_leave_types": list(balances.keys()),
            "total_policy_days": sum(balances.values()),
            "automation_modules": [
                "whatsapp_webhook",
                "ai_parser",
                "policy_checker",
                "google_sheets_logger",
            ],
            "status": "ready_for_dashboard",
        }
    )


@app.post("/api/chat")
def policy_chat():
    """AI chatbot endpoint for leave-policy questions."""
    data = request.get_json(silent=True) or {}
    question = data.get("question", "")

    if not question.strip():
        return jsonify({"error": "question is required"}), 400

    answer = leave_parser.ai_engine.answer_policy_question(
        question,
        policy_checker.DEFAULT_BALANCES,
    )
    return jsonify({"answer": answer})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
