"""Exceptions raised by the Heleket client."""

from dataclasses import dataclass
from typing import Optional

from aioheleket.typings.aliases import JsonObject


@dataclass(eq=False)
class HeleketError(Exception):
    """
    Base exception for all Heleket errors.
    """

    message: str

    def __str__(self) -> str:
        return self.message


@dataclass(eq=False)
class HeleketAPIError(HeleketError):
    """
    Base exception for Heleket API errors.

    Attributes:
        message: Human-readable error message.
        status_code: HTTP status code, when available.
        method: API path of the failed request.
        json_response: Decoded response body, when available.
        errors: Validation errors returned by the API.
    """

    status_code: Optional[int] = None
    method: Optional[str] = None
    json_response: Optional[JsonObject] = None
    errors: Optional[JsonObject] = None

    def __str__(self) -> str:
        """Return a readable representation including response details."""
        parts = [self.message]

        if self.status_code is not None:
            parts.append(f"status_code={self.status_code}")
        if self.method is not None:
            parts.append(f"method={self.method}")
        if self.json_response is not None:
            parts.append(f"response={self.json_response}")
        if self.errors is not None:
            parts.append(f"errors={self.errors}")

        return "; ".join(parts)


class HeleketServerError(HeleketAPIError):
    """Raised when the API responds with a 5xx status code."""


class HeleketValidationError(HeleketAPIError):
    """Raised when the API rejects request parameters."""


class InvalidCredentialsError(HeleketAPIError):
    """Raised when the API rejects the merchant ID or API key (HTTP 401)."""


class ClientDecodeError(HeleketAPIError):
    """Raised when a successful response cannot be decoded into the expected model."""


class NetworkError(HeleketAPIError):
    """Raised when the HTTP request fails before a response is received."""


class WebhookError(HeleketError):
    """Base exception for all webhook-related errors."""


class WebhookPayloadError(WebhookError):
    """Raised when the webhook payload is invalid."""


class WebhookSignatureError(WebhookError):
    """Raised when the webhook signature is missing or invalid."""


class WebhookConfigurationError(WebhookError):
    """Raised when the API key for a webhook type is not configured."""


__all__ = [
    "HeleketError",
    "HeleketAPIError",
    "HeleketServerError",
    "HeleketValidationError",
    "InvalidCredentialsError",
    "ClientDecodeError",
    "NetworkError",
    "WebhookError",
    "WebhookPayloadError",
    "WebhookConfigurationError",
    "WebhookSignatureError",
]
