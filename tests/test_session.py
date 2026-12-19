"""Transport behavior: lazy lifecycle, parsing, and the error contract."""

from __future__ import annotations

import asyncio
import json
from decimal import Decimal
from typing import Any, Dict, Type

import aresponses  # type: ignore[import-untyped]
import pytest
from aiohttp import ClientError
from pydantic import ValidationError

from aioheleket import AiohttpSession, SessionConfig
from aioheleket.exceptions import (
    ClientDecodeError,
    HeleketAPIError,
    HeleketServerError,
    HeleketValidationError,
    NetworkError,
)
from aioheleket.services.payment import Payment
from aioheleket.services.payment.methods import CreatePayment
from aioheleket.services.payout.methods import GetPayoutInfo
from tests.factories import (
    MERCHANT_ID,
    PAYMENT_KEY,
    PAYMENT_UUID,
    PAYOUT_KEY,
    PAYOUT_UUID,
)
from tests.payloads import PAYMENT_PAYLOAD

API_HOST = "api.heleket.hk"
API_URL = f"http://{API_HOST}/v1"
PAYMENT_PATH = "/v1/payment"
HTTP_BAD_GATEWAY = 502
DEFAULT_TIMEOUT_S = 20.0
DEFAULT_CONNECTOR_LIMIT = 10
DEFAULT_CONNECTOR_LIMIT_PER_HOST = 5


def _payment_method() -> CreatePayment:
    return CreatePayment(amount="10.50", currency="USDT", order_id="order-1")


def _json_response(status: int, payload: Dict[str, Any]) -> aresponses.Response:
    return aresponses.Response(
        body=json.dumps(payload),
        content_type="application/json",
        status=status,
    )


class TestAiohttpSessionSuccess:
    async def test_success_response_returns_parsed_model(self, session: AiohttpSession) -> None:
        async with aresponses.ResponsesMockServer() as arsps:
            arsps.add(
                API_HOST,
                PAYMENT_PATH,
                "POST",
                _json_response(200, {"state": 0, "result": PAYMENT_PAYLOAD}),
            )
            result = await session.send_request(
                MERCHANT_ID,
                PAYOUT_KEY,
                PAYMENT_KEY,
                _payment_method(),
            )
        await session.close()

        assert isinstance(result, Payment)
        assert result.uuid == PAYMENT_UUID
        assert result.amount == Decimal("10.50")
        assert result.from_ == "TPayerAddress"
        assert result.convert is not None
        assert result.convert.rate == "1"


class TestAiohttpSessionErrors:
    @pytest.mark.parametrize(
        ("status", "payload", "expected"),
        [
            (
                400,
                {"state": 1, "message": "Invalid payment method"},
                HeleketAPIError,
            ),
            (
                400,
                {"state": 1, "message": "Invalid", "errors": {"amount": ["bad"]}},
                HeleketValidationError,
            ),
            (
                422,
                {"state": 1, "message": "Validation failed", "errors": {"order_id": ["bad"]}},
                HeleketValidationError,
            ),
            (
                500,
                {"message": "Internal server error"},
                HeleketServerError,
            ),
            (
                200,
                {"state": 1, "message": "Logical error"},
                HeleketAPIError,
            ),
            (
                200,
                {"state": 1, "message": "Logical error", "errors": {"order_id": ["bad"]}},
                HeleketValidationError,
            ),
        ],
    )
    async def test_error_mapping(
        self,
        session: AiohttpSession,
        status: int,
        payload: Dict[str, Any],
        expected: Type[HeleketAPIError],
    ) -> None:
        async with aresponses.ResponsesMockServer() as arsps:
            arsps.add(API_HOST, PAYMENT_PATH, "POST", _json_response(status, payload))
            with pytest.raises(expected) as exc_info:
                await session.send_request(
                    MERCHANT_ID,
                    PAYOUT_KEY,
                    PAYMENT_KEY,
                    _payment_method(),
                )
        await session.close()

        assert isinstance(exc_info.value, HeleketAPIError)
        assert exc_info.value.status_code == status
        assert exc_info.value.method == "/payment"

    async def test_non_json_error_response_maps_to_api_error(self, session: AiohttpSession) -> None:
        async with aresponses.ResponsesMockServer() as arsps:
            arsps.add(
                API_HOST,
                PAYMENT_PATH,
                "POST",
                aresponses.Response(
                    body="Bad Gateway",
                    content_type="text/plain",
                    status=502,
                ),
            )
            with pytest.raises(HeleketAPIError) as exc_info:
                await session.send_request(
                    MERCHANT_ID,
                    PAYOUT_KEY,
                    PAYMENT_KEY,
                    _payment_method(),
                )
        await session.close()

        assert exc_info.value.status_code == HTTP_BAD_GATEWAY
        assert exc_info.value.message == "Bad Gateway"

    async def test_non_json_success_raises_decode_error(self, session: AiohttpSession) -> None:
        async with aresponses.ResponsesMockServer() as arsps:
            arsps.add(
                API_HOST,
                PAYMENT_PATH,
                "POST",
                aresponses.Response(
                    body="not json",
                    content_type="text/plain",
                    status=200,
                ),
            )
            with pytest.raises(ClientDecodeError, match="Failed to decode response"):
                await session.send_request(
                    MERCHANT_ID,
                    PAYOUT_KEY,
                    PAYMENT_KEY,
                    _payment_method(),
                )
        await session.close()

    async def test_invalid_result_raises_decode_error(self, session: AiohttpSession) -> None:
        async with aresponses.ResponsesMockServer() as arsps:
            arsps.add(
                API_HOST,
                PAYMENT_PATH,
                "POST",
                _json_response(200, {"state": 0, "result": {"uuid": "incomplete"}}),
            )
            with pytest.raises(ClientDecodeError, match="Failed to parse response"):
                await session.send_request(
                    MERCHANT_ID,
                    PAYOUT_KEY,
                    PAYMENT_KEY,
                    _payment_method(),
                )
        await session.close()

    async def test_missing_result_raises_api_error(self, session: AiohttpSession) -> None:
        async with aresponses.ResponsesMockServer() as arsps:
            arsps.add(API_HOST, PAYMENT_PATH, "POST", _json_response(200, {"state": 0}))
            with pytest.raises(HeleketAPIError, match="Failed to get result"):
                await session.send_request(
                    MERCHANT_ID,
                    PAYOUT_KEY,
                    PAYMENT_KEY,
                    _payment_method(),
                )
        await session.close()

    @pytest.mark.parametrize(
        "error",
        [
            ClientError("refused"),
            OSError("refused"),
            asyncio.TimeoutError(),
        ],
    )
    async def test_transport_errors_are_wrapped(
        self,
        session: AiohttpSession,
        monkeypatch: pytest.MonkeyPatch,
        error: BaseException,
    ) -> None:
        client_session = session._get_session()

        def fail(*args: Any, **kwargs: Any) -> Any:
            raise error

        monkeypatch.setattr(client_session, "request", fail)
        with pytest.raises(NetworkError, match="Failed to get response") as exc_info:
            await session.send_request(
                MERCHANT_ID,
                PAYOUT_KEY,
                PAYMENT_KEY,
                _payment_method(),
            )
        await session.close()

        assert exc_info.value.method == "/payment"

    async def test_programming_error_is_not_masked(
        self,
        session: AiohttpSession,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        client_session = session._get_session()

        def fail(*args: Any, **kwargs: Any) -> Any:
            raise TypeError("bug in request construction")

        monkeypatch.setattr(client_session, "request", fail)
        with pytest.raises(TypeError, match="bug in request construction"):
            await session.send_request(
                MERCHANT_ID,
                PAYOUT_KEY,
                PAYMENT_KEY,
                _payment_method(),
            )
        await session.close()

    async def test_missing_payment_key_raises_value_error(self, session: AiohttpSession) -> None:
        with pytest.raises(ValueError, match="payment API key"):
            await session.send_request(MERCHANT_ID, PAYOUT_KEY, None, _payment_method())
        await session.close()

    async def test_missing_payout_key_raises_value_error(self, session: AiohttpSession) -> None:
        method = GetPayoutInfo(uuid=PAYOUT_UUID)
        with pytest.raises(ValueError, match="payout API key"):
            await session.send_request(MERCHANT_ID, None, PAYMENT_KEY, method)
        await session.close()


class TestAiohttpSessionLifecycle:
    def test_session_creation_is_lazy(self) -> None:
        session = AiohttpSession()
        assert session._session is None

    async def test_close_releases_open_client_session(self) -> None:
        session = AiohttpSession()
        client_session = session._get_session()
        assert session._session is client_session
        assert not client_session.closed

        await session.close()

        assert session._session is None
        assert client_session.closed

    async def test_close_is_idempotent(self) -> None:
        session = AiohttpSession()
        await session.close()
        await session.close()

    async def test_session_reopens_after_close(self) -> None:
        session = AiohttpSession()
        first = session._get_session()
        await session.close()
        second = session._get_session()
        assert second is not first
        await session.close()

    def test_custom_api_url(self) -> None:
        session = AiohttpSession(api_url="https://custom.example.com/api")
        assert session._api_url == "https://custom.example.com/api"


class TestSessionConfig:
    def test_defaults(self) -> None:
        config = SessionConfig()
        assert config.timeout_s == DEFAULT_TIMEOUT_S
        assert config.connector_limit == DEFAULT_CONNECTOR_LIMIT
        assert config.connector_limit_per_host == DEFAULT_CONNECTOR_LIMIT_PER_HOST
        assert config.verify_ssl is True
        assert config.user_agent.startswith("aioheleket/")
        assert config.custom_headers == {}

    def test_custom_headers_are_not_shared_between_instances(self) -> None:
        first = SessionConfig()
        second = SessionConfig()
        first.custom_headers["X-Test"] = "1"
        assert second.custom_headers == {}

    def test_limit_per_host_cannot_exceed_limit(self) -> None:
        with pytest.raises(ValidationError, match="connector_limit_per_host cannot exceed connector_limit"):
            SessionConfig(connector_limit=1, connector_limit_per_host=2)

    @pytest.mark.parametrize(
        "payload",
        [
            {"timeout_s": 0},
            {"connector_limit": 0},
            {"connector_limit_per_host": 0},
            {"ttl_dns_cache": -1},
            {"unknown_field": True},
        ],
    )
    def test_invalid_values_are_rejected(self, payload: Dict[str, Any]) -> None:
        with pytest.raises(ValidationError):
            SessionConfig.model_validate(payload)
