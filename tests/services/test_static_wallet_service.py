from typing import Any, List
from uuid import UUID, uuid4

from aioheleket import HeleketClient
from aioheleket.services.static_wallet.methods import (
    BlockWallet,
    CreateWallet,
    GenerateQrCode,
    RefundOnBlockedAddress,
)
from aioheleket.services.static_wallet.methods import (
    TestWebhook as StaticWalletTestWebhook,
)
from aioheleket.services.static_wallet.service import StaticWalletService
from tests.conftest import MockSession, last_call


class TestStaticWalletService:
    def test_service_return(self, heleket_client: HeleketClient) -> None:
        assert isinstance(heleket_client.static_wallet_service(), StaticWalletService)

    async def test_test_webhook(
        self,
        heleket_client: HeleketClient,
        mock_session: MockSession,
        merchant_id: str,
        payment_key: str,
    ) -> None:
        response: List[Any] = []
        mock_session.response = response

        result = await heleket_client.static_wallet_service().test_webhook(
            url_callback="https://example.com/heleket/webhook",
            currency="USDT",
            network="ETH",
            order_id="wallet-1",
        )

        assert result is response
        called_merchant_id, called_key, method = last_call(mock_session)
        assert called_merchant_id == merchant_id
        assert called_key == payment_key
        assert isinstance(method, StaticWalletTestWebhook)
        assert method.__api_method__ == "/test-webhook/wallet"
        assert method.__http_method__ == "POST"
        assert method.__api_key_type__ == "payment"
        assert method.order_id == "wallet-1"
        assert method.uuid is None
        assert str(method.url_callback) == "https://example.com/heleket/webhook"
        assert method.currency == "USDT"
        assert method.network == "ETH"
        assert method.status == "paid"

    async def test_create_wallet(
        self,
        heleket_client: HeleketClient,
        mock_session: MockSession,
        payment_key: str,
    ) -> None:
        response = object()
        mock_session.response = response

        result = await heleket_client.static_wallet_service().create_wallet(
            currency="USDT",
            network="TRON",
            order_id="wallet-1",
            url_callback="https://example.com/heleket/webhook",
            from_referral_code="ref-1",
        )

        assert result is response
        _, called_key, method = last_call(mock_session)
        assert called_key == payment_key
        assert isinstance(method, CreateWallet)
        assert method.__api_method__ == "/wallet"
        assert method.__http_method__ == "POST"
        assert method.__api_key_type__ == "payment"
        assert method.currency == "USDT"
        assert method.network == "TRON"
        assert method.order_id == "wallet-1"
        assert str(method.url_callback) == "https://example.com/heleket/webhook"
        assert method.from_referral_code == "ref-1"

    async def test_block_wallet(
        self,
        heleket_client: HeleketClient,
        mock_session: MockSession,
        payment_key: str,
    ) -> None:
        response = object()
        mock_session.response = response

        result = await heleket_client.static_wallet_service().block_wallet(
            order_id="wallet-1",
            is_force_refund=True,
        )

        assert result is response
        _, called_key, method = last_call(mock_session)
        assert called_key == payment_key
        assert isinstance(method, BlockWallet)
        assert method.__api_method__ == "/wallet/block-address"
        assert method.__http_method__ == "POST"
        assert method.__api_key_type__ == "payment"
        assert method.order_id == "wallet-1"
        assert method.uuid is None
        assert method.is_force_refund is True

    async def test_generate_qr_code(
        self,
        heleket_client: HeleketClient,
        mock_session: MockSession,
        payment_key: str,
    ) -> None:
        response = object()
        mock_session.response = response
        wallet_uuid = str(uuid4())

        result = await heleket_client.static_wallet_service().generate_qr_code(wallet_uuid)

        assert result is response
        _, called_key, method = last_call(mock_session)
        assert called_key == payment_key
        assert isinstance(method, GenerateQrCode)
        assert method.__api_method__ == "/wallet/qr"
        assert method.__http_method__ == "POST"
        assert method.__api_key_type__ == "payment"
        assert method.wallet_address_uuid == UUID(wallet_uuid)

    async def test_blocked_address_refund(
        self,
        heleket_client: HeleketClient,
        mock_session: MockSession,
        payment_key: str,
    ) -> None:
        response = object()
        mock_session.response = response
        wallet_uuid = str(uuid4())

        result = await heleket_client.static_wallet_service().blocked_address_refund(
            refund_address="TRefundAddress",
            uuid=wallet_uuid,
        )

        assert result is response
        _, called_key, method = last_call(mock_session)
        assert called_key == payment_key
        assert isinstance(method, RefundOnBlockedAddress)
        assert method.__api_method__ == "/wallet/blocked-address-refund"
        assert method.__http_method__ == "POST"
        assert method.__api_key_type__ == "payment"
        assert method.address == "TRefundAddress"
        assert str(method.uuid) == wallet_uuid
        assert method.order_id is None
