import json
from decimal import Decimal
from typing import Dict, Mapping

import pytest

from aioheleket.exceptions import (
    WebhookConfigurationError,
    WebhookPayloadError,
    WebhookSignatureError,
)
from aioheleket.signature import create_signature
from aioheleket.webhooks import (
    PaymentWebhook,
    PayoutWebhook,
    WalletWebhook,
    WebhookVerifier,
)

PAYMENT_KEY = "payment-secret"
PAYOUT_KEY = "payout-secret"

PAYMENT_PAYLOAD = {
    "type": "payment",
    "uuid": "payment-uuid",
    "order_id": "order-1",
    "amount": "10.5",
    "payment_amount": "10.5",
    "payment_amount_usd": "10.5",
    "merchant_amount": "10",
    "commission": "0.5",
    "is_final": True,
    "status": "paid",
    "from": "0xpayer",
    "wallet_address_uuid": "wallet-uuid",
    "network": "eth",
    "currency": "USDT",
    "payer_currency": "USDT",
    "additional_data": "extra",
    "convert": {
        "to_currency": "USDT",
        "rate": "1",
        "amount": "10.5",
        "commission": "0.1",
    },
    "txid": "0xtx",
}

WALLET_PAYLOAD = {
    "type": "wallet",
    "uuid": "wallet-event-uuid",
    "order_id": "wallet-order",
    "amount": "20",
    "payment_amount": "20",
    "is_final": True,
    "status": "paid_over",
    "from": "0xpayer",
    "network": "tron",
    "currency": "USDT",
    "txid": "0xtx",
}

PAYOUT_PAYLOAD = {
    "type": "payout",
    "uuid": "payout-uuid",
    "order_id": "payout-order",
    "amount": "15",
    "merchant_amount": "15.5",
    "commission": "0.5",
    "is_final": True,
    "status": "paid",
    "txid": "0xtx",
    "currency": "USDT",
    "network": "tron",
    "payer_currency": "USDT",
    "payer_amount": "15",
}


def _signed_body(payload: Mapping[str, object], key: str, position: str = "last") -> str:
    unsigned = json.dumps(payload, separators=(",", ":"))
    sign = create_signature(unsigned, key)
    items = list(payload.items())
    if position == "first":
        items.insert(0, ("sign", sign))
    elif position == "last":
        items.append(("sign", sign))
    else:
        items.insert(len(items) // 2, ("sign", sign))
    return json.dumps(dict(items), separators=(",", ":"))


class TestWebhookVerifier:
    @pytest.mark.parametrize("position", ["first", "middle", "last"])
    def test_payment_webhook(self, position: str) -> None:
        body = _signed_body(PAYMENT_PAYLOAD, PAYMENT_KEY, position)
        verifier = WebhookVerifier(payment_api_key=PAYMENT_KEY)
        event = verifier.verify_raw(body)
        assert isinstance(event, PaymentWebhook)
        assert event.type == "payment"
        assert event.uuid == "payment-uuid"
        assert event.order_id == "order-1"
        assert event.amount == Decimal("10.5")
        assert event.commission == Decimal("0.5")
        assert event.is_final is True
        assert event.status == "paid"
        assert event.from_ == "0xpayer"
        assert event.convert is not None
        assert event.convert.rate == "1"
        assert event.is_successful() is True

    def test_accepts_bytes_body(self) -> None:
        body = _signed_body(PAYMENT_PAYLOAD, PAYMENT_KEY)
        verifier = WebhookVerifier(payment_api_key=PAYMENT_KEY)
        event = verifier.verify_raw(body.encode("utf-8"))
        assert isinstance(event, PaymentWebhook)

    def test_wallet_webhook(self) -> None:
        body = _signed_body(WALLET_PAYLOAD, PAYMENT_KEY)
        verifier = WebhookVerifier(payment_api_key=PAYMENT_KEY)
        event = verifier.verify_raw(body)
        assert isinstance(event, WalletWebhook)
        assert event.type == "wallet"
        assert event.uuid == "wallet-event-uuid"
        assert event.amount == Decimal("20")
        assert event.from_ == "0xpayer"
        assert event.is_successful() is True

    def test_payout_webhook(self) -> None:
        body = _signed_body(PAYOUT_PAYLOAD, PAYMENT_KEY)
        verifier = WebhookVerifier(payment_api_key=PAYMENT_KEY)
        event = verifier.verify_raw(body)
        assert isinstance(event, PayoutWebhook)
        assert event.type == "payout"
        assert event.uuid == "payout-uuid"
        assert event.amount == Decimal("15")
        assert event.merchant_amount == Decimal("15.5")
        assert event.payer_amount == Decimal("15")
        assert event.is_successful() is True

    @pytest.mark.parametrize(
        ("payload", "expected"),
        [
            ({**PAYMENT_PAYLOAD, "status": "paid_over"}, True),
            ({**PAYMENT_PAYLOAD, "status": "fail"}, False),
        ],
    )
    def test_payment_is_successful(self, payload: Dict[str, object], expected: bool) -> None:
        event = WebhookVerifier(payment_api_key=PAYMENT_KEY).verify_raw(_signed_body(payload, PAYMENT_KEY))
        assert isinstance(event, PaymentWebhook)
        assert event.is_successful() is expected

    @pytest.mark.parametrize(
        ("payload", "expected"),
        [
            ({**PAYOUT_PAYLOAD, "status": "paid"}, True),
            ({**PAYOUT_PAYLOAD, "status": "fail"}, False),
        ],
    )
    def test_payout_is_successful(self, payload: Dict[str, object], expected: bool) -> None:
        event = WebhookVerifier(payment_api_key=PAYMENT_KEY).verify_raw(_signed_body(payload, PAYMENT_KEY))
        assert isinstance(event, PayoutWebhook)
        assert event.is_successful() is expected

    def test_wrong_key_raises_signature_error(self) -> None:
        body = _signed_body(PAYMENT_PAYLOAD, PAYMENT_KEY)
        verifier = WebhookVerifier(payment_api_key="wrong-key")
        with pytest.raises(WebhookSignatureError, match="does not match"):
            verifier.verify_raw(body)

    def test_tampered_body_raises_signature_error(self) -> None:
        body = _signed_body(PAYMENT_PAYLOAD, PAYMENT_KEY)
        tampered = body.replace('"order_id":"order-1"', '"order_id":"order-2"')
        verifier = WebhookVerifier(payment_api_key=PAYMENT_KEY)
        with pytest.raises(WebhookSignatureError, match="does not match"):
            verifier.verify_raw(tampered)

    def test_missing_sign_raises_signature_error(self) -> None:
        body = json.dumps(PAYMENT_PAYLOAD, separators=(",", ":"))
        verifier = WebhookVerifier(payment_api_key=PAYMENT_KEY)
        with pytest.raises(WebhookSignatureError, match="missing or empty"):
            verifier.verify_raw(body)

    @pytest.mark.parametrize(
        "raw_body",
        [
            "{not json",
            "[]",
            '"string"',
        ],
    )
    def test_invalid_json_structure_raises_payload_error(self, raw_body: str) -> None:
        verifier = WebhookVerifier(payment_api_key=PAYMENT_KEY)
        with pytest.raises(WebhookPayloadError):
            verifier.verify_raw(raw_body)

    def test_invalid_utf8_raises_payload_error(self) -> None:
        verifier = WebhookVerifier(payment_api_key=PAYMENT_KEY)
        with pytest.raises(WebhookPayloadError, match="UTF-8"):
            verifier.verify_raw(b"\xff\xfe")

    def test_unknown_type_raises_payload_error(self) -> None:
        body = _signed_body({**PAYMENT_PAYLOAD, "type": "refund"}, PAYMENT_KEY)
        verifier = WebhookVerifier(payment_api_key=PAYMENT_KEY)
        with pytest.raises(WebhookPayloadError, match="Unsupported or missing webhook type"):
            verifier.verify_raw(body)

    def test_missing_type_raises_payload_error(self) -> None:
        payload = {key: value for key, value in PAYMENT_PAYLOAD.items() if key != "type"}
        body = _signed_body(payload, PAYMENT_KEY)
        verifier = WebhookVerifier(payment_api_key=PAYMENT_KEY)
        with pytest.raises(WebhookPayloadError, match="Unsupported or missing webhook type"):
            verifier.verify_raw(body)

    def test_model_validation_error_raises_payload_error(self) -> None:
        payload = {key: value for key, value in PAYMENT_PAYLOAD.items() if key != "uuid"}
        body = _signed_body(payload, PAYMENT_KEY)
        verifier = WebhookVerifier(payment_api_key=PAYMENT_KEY)
        with pytest.raises(WebhookPayloadError, match="Invalid 'payment' webhook payload"):
            verifier.verify_raw(body)

    def test_key_routing_separates_payment_and_payout_keys(self) -> None:
        verifier = WebhookVerifier(
            payment_api_key=PAYMENT_KEY,
            webhook_keys={"payout": PAYOUT_KEY},
        )
        payment_body = _signed_body(PAYMENT_PAYLOAD, PAYMENT_KEY)
        payout_body = _signed_body(PAYOUT_PAYLOAD, PAYOUT_KEY)

        assert isinstance(verifier.verify_raw(payment_body), PaymentWebhook)
        assert isinstance(verifier.verify_raw(payout_body), PayoutWebhook)

        with pytest.raises(WebhookSignatureError, match="does not match"):
            verifier.verify_raw(_signed_body(PAYOUT_PAYLOAD, PAYMENT_KEY))

        with pytest.raises(WebhookSignatureError, match="does not match"):
            verifier.verify_raw(_signed_body(PAYMENT_PAYLOAD, PAYOUT_KEY))

    def test_wallet_key_override(self) -> None:
        verifier = WebhookVerifier(webhook_keys={"wallet": "wallet-secret"})
        body = _signed_body(WALLET_PAYLOAD, "wallet-secret")
        event = verifier.verify_raw(body)
        assert isinstance(event, WalletWebhook)

    def test_no_keys_raises_configuration_error(self) -> None:
        with pytest.raises(WebhookConfigurationError, match="At least one webhook API key"):
            WebhookVerifier()

    @pytest.mark.parametrize(
        "webhook_keys",
        [
            {"unknown": "secret"},
            {"payment": ""},
        ],
    )
    def test_invalid_key_configuration_raises_value_error(self, webhook_keys: Mapping[str, str]) -> None:
        with pytest.raises(ValueError, match="Invalid webhook key configuration"):
            WebhookVerifier(webhook_keys=webhook_keys)

    def test_unconfigured_event_type_raises_configuration_error(self) -> None:
        verifier = WebhookVerifier(webhook_keys={"payout": PAYOUT_KEY})
        body = _signed_body(PAYMENT_PAYLOAD, PAYMENT_KEY)
        with pytest.raises(WebhookConfigurationError, match="No API key configured"):
            verifier.verify_raw(body)
