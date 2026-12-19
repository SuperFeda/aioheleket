import json
from typing import Mapping

import pytest

from aioheleket import HeleketClient
from aioheleket.session import AiohttpSession
from aioheleket.signature import create_signature
from aioheleket.webhooks import PaymentWebhook, PayoutWebhook, WebhookVerifier

from .conftest import MockSession


def _signed_webhook(payload: Mapping[str, object], key: str) -> str:
    unsigned = json.dumps(payload, separators=(",", ":"))
    sign = create_signature(unsigned, key)
    return unsigned[:-1] + ',"sign":"' + sign + '"}'


class TestClient:
    def test_services_are_cached(self, heleket_client: HeleketClient) -> None:
        assert heleket_client.payment_service() is heleket_client.payment_service()
        assert heleket_client.payout_service() is heleket_client.payout_service()
        assert heleket_client.static_wallet_service() is heleket_client.static_wallet_service()
        assert heleket_client.finance_service() is heleket_client.finance_service()

    def test_webhook_verifier(self, heleket_client: HeleketClient) -> None:
        assert isinstance(heleket_client.webhook_verifier(), WebhookVerifier)

    def test_webhook_verifier_uses_payment_key_by_default(self, merchant_id: str, payment_key: str) -> None:
        client = HeleketClient(merchant_id=merchant_id, payment_api_key=payment_key)
        payload = {
            "type": "payout",
            "uuid": "payout-uuid",
            "order_id": "order-1",
            "amount": "1",
            "is_final": True,
            "status": "paid",
        }
        event = client.webhook_verifier().verify_raw(_signed_webhook(payload, payment_key))
        assert isinstance(event, PayoutWebhook)

    def test_webhook_verifier_passes_key_overrides(self, merchant_id: str, payment_key: str, payout_key: str) -> None:
        client = HeleketClient(
            merchant_id=merchant_id,
            payment_api_key=payment_key,
            payout_api_key=payout_key,
        )
        payment_payload = {
            "type": "payment",
            "uuid": "payment-uuid",
            "order_id": "order-1",
            "amount": "1",
            "is_final": True,
            "status": "paid",
        }
        payout_payload = {
            "type": "payout",
            "uuid": "payout-uuid",
            "order_id": "order-2",
            "amount": "1",
            "is_final": True,
            "status": "paid",
        }
        verifier = client.webhook_verifier(webhook_keys={"payout": payout_key})

        payment_event = verifier.verify_raw(_signed_webhook(payment_payload, payment_key))
        payout_event = verifier.verify_raw(_signed_webhook(payout_payload, payout_key))

        assert isinstance(payment_event, PaymentWebhook)
        assert isinstance(payout_event, PayoutWebhook)

    def test_empty_merchant_id(self) -> None:
        with pytest.raises(ValueError, match="Merchant ID is empty"):
            HeleketClient(merchant_id="")

    @pytest.mark.parametrize(
        "service_name",
        ["payment_service", "finance_service", "static_wallet_service"],
    )
    def test_payment_key_is_required(
        self,
        merchant_id: str,
        payout_key: str,
        service_name: str,
    ) -> None:
        client = HeleketClient(merchant_id=merchant_id, payout_api_key=payout_key)
        with pytest.raises(ValueError, match="payment API key"):
            getattr(client, service_name)()

    def test_payout_key_is_required(self, merchant_id: str, payment_key: str) -> None:
        client = HeleketClient(merchant_id=merchant_id, payment_api_key=payment_key)
        with pytest.raises(ValueError, match="payout API key"):
            client.payout_service()

    async def test_close_session_does_not_close_external_session(
        self,
        heleket_client: HeleketClient,
        mock_session: MockSession,
    ) -> None:
        await heleket_client.close_session()
        assert mock_session.closed is False

    async def test_close_session_closes_owned_session(self, merchant_id: str, payment_key: str) -> None:
        client = HeleketClient(merchant_id=merchant_id, payment_api_key=payment_key)
        session = client._get_session()
        assert isinstance(session, AiohttpSession)
        await client.close_session()
        assert session._session is None
        assert client._session is None

    async def test_async_context_manager_closes_session(self, merchant_id: str, payment_key: str) -> None:
        async with HeleketClient(merchant_id=merchant_id, payment_api_key=payment_key) as client:
            assert isinstance(client._get_session(), AiohttpSession)
        assert client._session is None
