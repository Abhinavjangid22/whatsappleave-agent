import json
import logging
import os
from typing import Any, Dict, Optional

from openai import OpenAI

logger = logging.getLogger(__name__)


class AIEngine:
    """OpenAI-powered extraction engine for WhatsApp leave messages."""

    def __init__(self, model: Optional[str] = None):
        self.model = model or os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.client = OpenAI(api_key=self.api_key) if self.api_key else None

    def extract_leave_details(self, message: str) -> Dict[str, Any]:
        if not self.client:
            logger.warning("OPENAI_API_KEY is not configured. Falling back to rule parser.")
            return {}

        system_prompt = (
            "You extract employee leave requests from WhatsApp messages. "
            "Return only valid JSON with keys: employee_name, leave_type, "
            "start_date, end_date, reason, language, confidence. "
            "Dates must be ISO format YYYY-MM-DD when possible. "
            "If a value is missing, use null. leave_type should be one of "
            "sick, casual, annual, unpaid, maternity, paternity, other."
        )

        try:
            completion = self.client.chat.completions.create(
                model=self.model,
                temperature=0,
                response_format={"type": "json_object"},
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": message},
                ],
            )
            content = completion.choices[0].message.content or "{}"
            return json.loads(content)
        except Exception:
            logger.exception("OpenAI extraction failed. Falling back to rule parser.")
            return {}

    def answer_policy_question(self, question: str, balances: Dict[str, int]) -> str:
        if not self.client:
            return (
                "AI chatbot is configured but OPENAI_API_KEY is missing. "
                f"Current leave balances are: {balances}."
            )

        try:
            completion = self.client.chat.completions.create(
                model=self.model,
                temperature=0.2,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are LeaveFlow-AI, an HR leave policy assistant. "
                            "Answer briefly using the provided leave balances."
                        ),
                    },
                    {
                        "role": "user",
                        "content": f"Leave balances: {balances}\nQuestion: {question}",
                    },
                ],
            )
            return completion.choices[0].message.content or "No answer generated."
        except Exception:
            logger.exception("OpenAI policy chat failed.")
            return "Sorry, I could not answer the policy question right now."
