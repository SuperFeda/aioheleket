"""Every service method, end to end against a real local HTTP server.

The service tests assert method binding and payload construction; these tests
close the loop by driving the public client and checking the method, path,
query, body and signature that actually left the process.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Awaitable, Callable, List, Tuple

import pytest

from aioheleket import HeleketClient, SessionConfig
from aioheleket.enums import (
    PaymentStatus,
    PayoutStatus,
    Priority,
    StaticWalletStatus,
)
from aioheleket.signature import create_signature
from tests.factories import (
    MERCHANT_ID,
    ORDER_ID,
    PAYMENT_KEY,
    PAYMENT_UUID,
    PAYOUT_KEY,
    PAYOUT_ORDER_ID,
    PAYOUT_UUID,
    WALLET_ORDER_ID,
    WALLET_UUID,
)
from tests.payloads import (
    AML_LINK_LIST,
    BALANCE_RESULT_LIST,
    BLOCK_WALLET_PAYLOAD,
    COURSE_LIST,
    DISCOUNT_LIST,
    DISCOUNT_PAYLOAD,
    EMPTY_LIST,
    PAYMENT_HISTORY_PAYLOAD,
    PAYMENT_PAYLOAD,
    PAYOUT_HISTORY_PAYLOAD,
    PAYOUT_PAYLOAD,
    PAYOUT_WITHDRAWAL_PAYLOAD,
    QR_CODE_PAYLOAD,
    REFUND_BLOCKED_PAYLOAD,
    SERVICE_LIST,
    STATIC_WALLET_PAYLOAD,
    TRANSFER_PAYLOAD,
)
from tests.server import RecordingServer

DATE_FROM = datetime(2026, 1, 2, 3, 4, 5, tzinfo=timezone.utc)
DATE_TO = datetime(2026, 1, 3, 4, 5, 6, tzinfo=timezone.utc)
URL_CALLBACK = "https://example.com/heleket/webhook"

Case = Tuple[str, Callable[[HeleketClient], Awaitable[Any]], str, str, Any]

CASES: List[Case] = [
    (
        "finance_exchange_rate",
        lambda c: c.finance_service().exchange_rate("USDT"),
        "GET",
        "/exchange-rate/USDT/list",
        COURSE_LIST,
    ),
    (
        "finance_balance",
        lambda c: c.finance_service().balance(),
        "POST",
        "/balance",
        BALANCE_RESULT_LIST,
    ),
    (
        "payment_test_webhook",
        lambda c: c.payment_service().test_webhook(
            url_callback=URL_CALLBACK,
            currency="USDT",
            network="ETH",
            status=PaymentStatus.PAID,
            order_id=ORDER_ID,
        ),
        "POST",
        "/test-webhook/payment",
        EMPTY_LIST,
    ),
    (
        "payment_resend_webhook",
        lambda c: c.payment_service().resend_webhook(order_id=ORDER_ID),
        "POST",
        "/payment/resend",
        EMPTY_LIST,
    ),
    (
        "payment_create_invoice",
        lambda c: c.payment_service().create_invoice(
            amount="10.50",
            currency="USDT",
            order_id=ORDER_ID,
            lifetime=600,
            network="ETH",
            url_callback=URL_CALLBACK,
            accuracy_payment_percent="1.5",
        ),
        "POST",
        "/payment",
        PAYMENT_PAYLOAD,
    ),
    (
        "payment_info",
        lambda c: c.payment_service().payment_info(order_id=ORDER_ID),
        "POST",
        "/payment/info",
        PAYMENT_PAYLOAD,
    ),
    (
        "payment_get_aml_links",
        lambda c: c.payment_service().get_aml_links(order_id=ORDER_ID),
        "POST",
        "/payment/aml-links",
        AML_LINK_LIST,
    ),
    (
        "payment_generate_qr_code",
        lambda c: c.payment_service().generate_qr_code(PAYMENT_UUID),
        "POST",
        "/payment/qr",
        QR_CODE_PAYLOAD,
    ),
    (
        "payment_refund",
        lambda c: c.payment_service().refund_payment(
            refund_address="refund-address",
            is_subtract=True,
            order_id=ORDER_ID,
            amount="5",
        ),
        "POST",
        "/payment/refund",
        EMPTY_LIST,
    ),
    (
        "payment_history",
        lambda c: c.payment_service().payment_history(
            date_from=DATE_FROM,
            date_to=DATE_TO,
            cursor="cursor-1",
        ),
        "POST",
        "/payment/list",
        PAYMENT_HISTORY_PAYLOAD,
    ),
    (
        "payment_services_info",
        lambda c: c.payment_service().services_info(),
        "POST",
        "/payment/services",
        SERVICE_LIST,
    ),
    (
        "payment_discount_list",
        lambda c: c.payment_service().discount_list(),
        "POST",
        "/payment/discount/list",
        DISCOUNT_LIST,
    ),
    (
        "payment_set_discount",
        lambda c: c.payment_service().set_discount(
            currency="USDT",
            network="ETH",
            discount_percent=5,
        ),
        "POST",
        "/payment/discount/set",
        DISCOUNT_PAYLOAD,
    ),
    (
        "payout_test_webhook",
        lambda c: c.payout_service().test_webhook(
            url_callback=URL_CALLBACK,
            currency="USDT",
            network="ETH",
            status=PayoutStatus.PAID,
            order_id=PAYOUT_ORDER_ID,
        ),
        "POST",
        "/test-webhook/payout",
        EMPTY_LIST,
    ),
    (
        "payout_create_invoice",
        lambda c: c.payout_service().create_invoice(
            amount="25.5",
            currency="USDT",
            order_id=PAYOUT_ORDER_ID,
            address="TWalletAddress",
            is_subtract=True,
            network="TRON",
            url_callback=URL_CALLBACK,
            to_currency="USDT",
            course_source="Binance",
            from_currency="USDT",
            priority=Priority.HIGH,
            memo="memo-1",
        ),
        "POST",
        "/payout",
        PAYOUT_PAYLOAD,
    ),
    (
        "payout_calc",
        lambda c: c.payout_service().calc(
            amount="10",
            address="TWalletAddress",
            currency="USDT",
            is_subtract=False,
            network="TRON",
        ),
        "POST",
        "/payout/calc",
        PAYOUT_WITHDRAWAL_PAYLOAD,
    ),
    (
        "payout_transfer_to_personal_wallet",
        lambda c: c.payout_service().transfer_to_personal_wallet(
            amount="5",
            currency="USDT",
        ),
        "POST",
        "/transfer/to-personal",
        TRANSFER_PAYLOAD,
    ),
    (
        "payout_transfer_to_business_wallet",
        lambda c: c.payout_service().transfer_to_business_wallet(
            amount="7",
            currency="BTC",
        ),
        "POST",
        "/transfer/to-business",
        TRANSFER_PAYLOAD,
    ),
    (
        "payout_info",
        lambda c: c.payout_service().payout_info(uuid=PAYOUT_UUID),
        "POST",
        "/payout/info",
        PAYOUT_PAYLOAD,
    ),
    (
        "payout_history",
        lambda c: c.payout_service().payout_history(
            date_from=DATE_FROM,
            date_to=DATE_TO,
            cursor="cursor-1",
        ),
        "POST",
        "/payout/list",
        PAYOUT_HISTORY_PAYLOAD,
    ),
    (
        "payout_services_info",
        lambda c: c.payout_service().services_info(),
        "POST",
        "/payout/services",
        SERVICE_LIST,
    ),
    (
        "static_wallet_test_webhook",
        lambda c: c.static_wallet_service().test_webhook(
            url_callback=URL_CALLBACK,
            currency="USDT",
            network="ETH",
            status=StaticWalletStatus.PAID,
            order_id=WALLET_ORDER_ID,
        ),
        "POST",
        "/test-webhook/wallet",
        EMPTY_LIST,
    ),
    (
        "static_wallet_create_wallet",
        lambda c: c.static_wallet_service().create_wallet(
            currency="USDT",
            network="TRON",
            order_id=WALLET_ORDER_ID,
            url_callback=URL_CALLBACK,
            from_referral_code="ref-1",
        ),
        "POST",
        "/wallet",
        STATIC_WALLET_PAYLOAD,
    ),
    (
        "static_wallet_block_wallet",
        lambda c: c.static_wallet_service().block_wallet(
            order_id=WALLET_ORDER_ID,
            is_force_refund=True,
        ),
        "POST",
        "/wallet/block-address",
        BLOCK_WALLET_PAYLOAD,
    ),
    (
        "static_wallet_generate_qr_code",
        lambda c: c.static_wallet_service().generate_qr_code(WALLET_UUID),
        "POST",
        "/wallet/qr",
        QR_CODE_PAYLOAD,
    ),
    (
        "static_wallet_blocked_address_refund",
        lambda c: c.static_wallet_service().blocked_address_refund(
            refund_address="TRefundAddress",
            uuid=WALLET_UUID,
        ),
        "POST",
        "/wallet/blocked-address-refund",
        REFUND_BLOCKED_PAYLOAD,
    ),
]


def _client(api_url: str, **kwargs: Any) -> HeleketClient:
    return HeleketClient(
        merchant_id=MERCHANT_ID,
        payment_api_key=PAYMENT_KEY,
        payout_api_key=PAYOUT_KEY,
        api_url=api_url,
        **kwargs,
    )


@pytest.mark.parametrize(
    ("_name", "call", "verb", "path", "response"),
    CASES,
    ids=[case[0] for case in CASES],
)
async def test_reaches_documented_endpoint(
    _name: str,
    call: Callable[[HeleketClient], Awaitable[Any]],
    verb: str,
    path: str,
    response: Any,
) -> None:
    async with RecordingServer(response) as server, _client(server.url) as client:
        await call(client)

    (request,) = server.requests
    assert request["method"] == verb
    assert request["path"] == path


class TestRequestShape:
    async def test_post_sends_json_body_and_signature(self) -> None:
        async with RecordingServer(PAYMENT_PAYLOAD) as server, _client(server.url) as client:
            await client.payment_service().create_invoice(
                amount="10.50",
                currency="USDT",
                order_id=ORDER_ID,
                lifetime=600,
                network="ETH",
                url_callback=URL_CALLBACK,
                accuracy_payment_percent="1.5",
            )

        (request,) = server.requests
        assert request["query"] == {}
        assert request["body"] == {
            "amount": "10.50",
            "currency": "USDT",
            "order_id": ORDER_ID,
            "network": "ETH",
            "url_callback": URL_CALLBACK,
            "is_payment_multiple": True,
            "lifetime": 600,
            "subtract": 0,
            "accuracy_payment_percent": "1.5",
            "is_refresh": False,
        }
        assert request["headers"]["merchant"] == MERCHANT_ID
        assert request["headers"]["sign"] == create_signature(request["body_text"], PAYMENT_KEY)
        assert request["headers"]["Accept"] == "application/json"
        assert request["headers"]["Content-Type"] == "application/json"
        assert request["headers"]["User-Agent"].startswith("aioheleket/")

    async def test_get_sends_no_body_or_query(self) -> None:
        async with RecordingServer(COURSE_LIST) as server, _client(server.url) as client:
            await client.finance_service().exchange_rate("USDT")

        (request,) = server.requests
        assert request["method"] == "GET"
        assert request["path"] == "/exchange-rate/USDT/list"
        assert request["query"] == {}
        assert request["body"] is None

    async def test_path_segment_is_url_quoted(self) -> None:
        async with RecordingServer(COURSE_LIST) as server, _client(server.url) as client:
            await client.finance_service().exchange_rate("../../admin?x=1")

        (request,) = server.requests
        assert request["raw_path"] == "/exchange-rate/..%2F..%2Fadmin%3Fx=1/list"

    async def test_query_fields_do_not_leak_into_body(self) -> None:
        async with RecordingServer(PAYMENT_HISTORY_PAYLOAD) as server, _client(server.url) as client:
            await client.payment_service().payment_history(
                date_from=DATE_FROM,
                date_to=DATE_TO,
                cursor="cursor-1",
            )

        (request,) = server.requests
        assert request["query"] == {"cursor": "cursor-1"}
        assert request["body"] == {
            "date_from": "2026-01-02 03:04:05",
            "date_to": "2026-01-03 04:05:06",
        }

    async def test_custom_headers_are_applied_with_protected_defaults(self) -> None:
        config = SessionConfig(
            user_agent="config-agent/1.0",
            custom_headers={
                "X-Trace": "trace-1",
                "Accept": "text/plain",
                "Content-Type": "text/plain",
                "User-Agent": "custom-agent/2.0",
            },
        )
        recording = RecordingServer(BALANCE_RESULT_LIST)
        async with recording as server, _client(server.url, session_config=config) as client:
            await client.finance_service().balance()

        (request,) = server.requests
        headers = request["headers"]
        assert headers["X-Trace"] == "trace-1"
        assert headers["Accept"] == "application/json"
        assert headers["Content-Type"] == "application/json"
        assert headers["User-Agent"] == "custom-agent/2.0"
