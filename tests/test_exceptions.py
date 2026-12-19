"""Exception hierarchy and readable error formatting."""

from __future__ import annotations

from typing import Type

import pytest

from aioheleket.exceptions import (
    ClientDecodeError,
    HeleketAPIError,
    HeleketError,
    HeleketServerError,
    HeleketValidationError,
    NetworkError,
    WebhookConfigurationError,
    WebhookError,
    WebhookPayloadError,
    WebhookSignatureError,
)


class TestHeleketError:
    def test_str_returns_message(self) -> None:
        assert str(HeleketError("plain failure")) == "plain failure"


class TestHeleketAPIError:
    def test_str_without_optional_fields(self) -> None:
        assert str(HeleketAPIError("boom")) == "boom"

    def test_str_includes_available_details(self) -> None:
        exc = HeleketAPIError(
            message="boom",
            status_code=400,
            method="/payment",
            json_response={"state": 1, "message": "boom"},
            errors={"amount": ["bad"]},
        )
        text = str(exc)
        assert text.startswith("boom")
        assert "status_code=400" in text
        assert "method=/payment" in text
        assert "response={'state': 1, 'message': 'boom'}" in text
        assert "errors={'amount': ['bad']}" in text


class TestHierarchy:
    @pytest.mark.parametrize(
        "exception_type",
        [
            HeleketAPIError,
            HeleketServerError,
            HeleketValidationError,
            ClientDecodeError,
            NetworkError,
        ],
    )
    def test_api_errors_are_heleket_errors(self, exception_type: Type[HeleketAPIError]) -> None:
        assert issubclass(exception_type, HeleketAPIError)
        assert issubclass(exception_type, HeleketError)

    @pytest.mark.parametrize(
        "exception_type",
        [
            WebhookPayloadError,
            WebhookSignatureError,
            WebhookConfigurationError,
        ],
    )
    def test_webhook_errors_are_heleket_errors(self, exception_type: Type[WebhookError]) -> None:
        assert issubclass(exception_type, WebhookError)
        assert issubclass(exception_type, HeleketError)
