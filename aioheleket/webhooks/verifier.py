"""Verify signatures of incoming Heleket webhook requests."""

from __future__ import annotations

import hmac
import json
import re
from typing import Dict, Mapping, Optional, Union

from pydantic import TypeAdapter, ValidationError

from aioheleket.exceptions import (
    WebhookConfigurationError,
    WebhookPayloadError,
    WebhookSignatureError,
)
from aioheleket.signature import create_signature
from aioheleket.webhooks.types import WebhookEvent

_WEBHOOK_TYPES = ("payment", "wallet", "payout")
_EVENT_ADAPTER: TypeAdapter[WebhookEvent] = TypeAdapter(WebhookEvent)


class WebhookVerifier:
    """Verify raw Heleket webhooks and return typed events."""

    def __init__(
        self,
        payment_api_key: Optional[str] = None,
        webhook_keys: Optional[Mapping[str, str]] = None,
    ) -> None:
        self._api_keys: Dict[str, Optional[str]] = {
            "payment": payment_api_key,
            "wallet": payment_api_key,
            "payout": payment_api_key,
        }

        for event_type, api_key in (webhook_keys or {}).items():
            if event_type not in _WEBHOOK_TYPES or not api_key:
                raise ValueError(f"Invalid webhook key configuration: {event_type!r}")
            self._api_keys[event_type] = api_key

        if not any(self._api_keys.values()):
            raise WebhookConfigurationError("At least one webhook API key must be provided")

    def verify_raw(self, raw_body: Union[bytes, str]) -> WebhookEvent:
        """Verify an unmodified HTTP body and return its typed webhook event."""
        try:
            body = raw_body.decode("utf-8") if isinstance(raw_body, bytes) else raw_body
            if not isinstance(body, str):
                raise TypeError("raw_body must be bytes or str")
            payload = json.loads(body)
        except UnicodeDecodeError as exc:
            raise WebhookPayloadError("Webhook body is not valid UTF-8") from exc
        except json.JSONDecodeError as exc:
            raise WebhookPayloadError("Webhook body is not valid JSON") from exc

        if not isinstance(payload, dict):
            raise WebhookPayloadError("Webhook body must be a JSON object")

        event_type = payload.get("type")
        received_sign = payload.get("sign")

        if not isinstance(event_type, str) or event_type not in _WEBHOOK_TYPES:
            raise WebhookPayloadError(f"Unsupported or missing webhook type: {event_type!r}")

        if not isinstance(received_sign, str) or not received_sign:
            raise WebhookSignatureError("Webhook sign is missing or empty")

        api_key = self._api_keys.get(event_type)
        if not api_key:
            raise WebhookConfigurationError(f"No API key configured for {event_type!r} webhook")

        unsigned_body = _strip_sign_field(body, received_sign)
        expected_sign = create_signature(unsigned_body, api_key)

        if not hmac.compare_digest(expected_sign, received_sign):
            raise WebhookSignatureError("Webhook signature does not match")

        try:
            return _EVENT_ADAPTER.validate_python(payload)
        except ValidationError as exc:
            raise WebhookPayloadError(f"Invalid {event_type!r} webhook payload") from exc


def _strip_sign_field(body: str, sign: str) -> str:
    """Remove the sign property while preserving the remaining raw JSON text."""
    match = re.search(r'"sign"\s*:\s*"' + re.escape(sign) + r'"', body)

    if match is None:
        raise WebhookSignatureError("Sign field was not found in the original body")

    start, end = match.span()

    comma_before = re.search(r",\s*$", body[:start])
    if comma_before:
        return body[: comma_before.start()] + body[end:]

    comma_after = re.match(r"\s*,", body[end:])
    if comma_after:
        return body[:start] + body[end + comma_after.end() :]

    return body[:start] + body[end:]


__all__ = ["WebhookVerifier"]
