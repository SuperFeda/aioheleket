from datetime import datetime, timezone
from typing import Any, List
from uuid import uuid4

from aioheleket import HeleketClient
from aioheleket.enums import PayoutStatus, Priority
from aioheleket.services.payout.methods import (
    CreatePayout,
    CreatePayoutWithdrawalAmount,
    GetPayoutHistory,
    GetPayoutInfo,
    GetServicesInfo,
    TransferToBusiness,
    TransferToPersonal,
)
from aioheleket.services.payout.methods import (
    TestWebhook as PayoutTestWebhook,
)
from aioheleket.services.payout.service import PayoutService
from tests.conftest import MockSession, last_call


class TestPayoutService:
    def test_service_return(self, heleket_client: HeleketClient) -> None:
        assert isinstance(heleket_client.payout_service(), PayoutService)

    async def test_test_webhook_uses_payment_key(
        self,
        heleket_client: HeleketClient,
        mock_session: MockSession,
        merchant_id: str,
        payment_key: str,
    ) -> None:
        response: List[Any] = []
        mock_session.response = response

        result = await heleket_client.payout_service().test_webhook(
            url_callback="https://example.com/heleket/webhook",
            currency="USDT",
            network="ETH",
            status=PayoutStatus.PAID,
            order_id="payout-1",
        )

        assert result is response
        called_merchant_id, called_key, method = last_call(mock_session)
        assert called_merchant_id == merchant_id
        assert called_key == payment_key
        assert isinstance(method, PayoutTestWebhook)
        assert method.__api_method__ == "/test-webhook/payout"
        assert method.__http_method__ == "POST"
        assert method.__api_key_type__ == "payment"
        assert method.order_id == "payout-1"
        assert method.uuid is None
        assert str(method.url_callback) == "https://example.com/heleket/webhook"
        assert method.currency == "USDT"
        assert method.network == "ETH"
        assert method.status == "paid"

    async def test_create_invoice(
        self,
        heleket_client: HeleketClient,
        mock_session: MockSession,
        merchant_id: str,
        payout_key: str,
    ) -> None:
        response = object()
        mock_session.response = response

        result = await heleket_client.payout_service().create_invoice(
            amount="25.5",
            currency="USDT",
            order_id="payout-1",
            address="TWalletAddress",
            is_subtract=True,
            network="TRON",
            url_callback="https://example.com/heleket/webhook",
            to_currency="USDT",
            course_source="Binance",
            from_currency="USDT",
            priority=Priority.HIGH,
            memo="memo-1",
        )

        assert result is response
        called_merchant_id, called_key, method = last_call(mock_session)
        assert called_merchant_id == merchant_id
        assert called_key == payout_key
        assert isinstance(method, CreatePayout)
        assert method.__api_method__ == "/payout"
        assert method.__http_method__ == "POST"
        assert method.__api_key_type__ == "payout"
        assert method.amount == "25.5"
        assert method.currency == "USDT"
        assert method.order_id == "payout-1"
        assert method.address == "TWalletAddress"
        assert method.is_subtract is True
        assert method.network == "TRON"
        assert str(method.url_callback) == "https://example.com/heleket/webhook"
        assert method.to_currency == "USDT"
        assert method.course_source == "Binance"
        assert method.from_currency == "USDT"
        assert method.priority == "high"
        assert method.memo == "memo-1"

    async def test_calc(
        self,
        heleket_client: HeleketClient,
        mock_session: MockSession,
        payout_key: str,
    ) -> None:
        response = object()
        mock_session.response = response

        result = await heleket_client.payout_service().calc(
            amount="10",
            address="TWalletAddress",
            currency="USDT",
            is_subtract=False,
            network="TRON",
        )

        assert result is response
        _, called_key, method = last_call(mock_session)
        assert called_key == payout_key
        assert isinstance(method, CreatePayoutWithdrawalAmount)
        assert method.__api_method__ == "/payout/calc"
        assert method.__http_method__ == "POST"
        assert method.__api_key_type__ == "payout"
        assert method.amount == "10"
        assert method.address == "TWalletAddress"
        assert method.currency == "USDT"
        assert method.is_subtract is False
        assert method.network == "TRON"
        assert method.priority == Priority.RECOMMENDED.value

    async def test_transfer_to_personal_wallet(
        self,
        heleket_client: HeleketClient,
        mock_session: MockSession,
        payout_key: str,
    ) -> None:
        response = object()
        mock_session.response = response

        result = await heleket_client.payout_service().transfer_to_personal_wallet(
            amount="5",
            currency="USDT",
        )

        assert result is response
        _, called_key, method = last_call(mock_session)
        assert called_key == payout_key
        assert isinstance(method, TransferToPersonal)
        assert method.__api_method__ == "/transfer/to-personal"
        assert method.__http_method__ == "POST"
        assert method.__api_key_type__ == "payout"
        assert method.amount == "5"
        assert method.currency == "USDT"

    async def test_transfer_to_business_wallet(
        self,
        heleket_client: HeleketClient,
        mock_session: MockSession,
        payout_key: str,
    ) -> None:
        response = object()
        mock_session.response = response

        result = await heleket_client.payout_service().transfer_to_business_wallet(
            amount="7",
            currency="BTC",
        )

        assert result is response
        _, called_key, method = last_call(mock_session)
        assert called_key == payout_key
        assert isinstance(method, TransferToBusiness)
        assert method.__api_method__ == "/transfer/to-business"
        assert method.__http_method__ == "POST"
        assert method.__api_key_type__ == "payout"
        assert method.amount == "7"
        assert method.currency == "BTC"

    async def test_payout_info(
        self,
        heleket_client: HeleketClient,
        mock_session: MockSession,
        payout_key: str,
    ) -> None:
        response = object()
        mock_session.response = response
        payout_uuid = str(uuid4())

        result = await heleket_client.payout_service().payout_info(uuid=payout_uuid)

        assert result is response
        _, called_key, method = last_call(mock_session)
        assert called_key == payout_key
        assert isinstance(method, GetPayoutInfo)
        assert method.__api_method__ == "/payout/info"
        assert method.__http_method__ == "POST"
        assert method.__api_key_type__ == "payout"
        assert str(method.uuid) == payout_uuid
        assert method.order_id is None

    async def test_payout_history(
        self,
        heleket_client: HeleketClient,
        mock_session: MockSession,
        payout_key: str,
    ) -> None:
        response = object()
        mock_session.response = response
        date_from = datetime(2026, 1, 2, 3, 4, 5, tzinfo=timezone.utc)
        date_to = datetime(2026, 1, 3, 4, 5, 6, tzinfo=timezone.utc)

        result = await heleket_client.payout_service().payout_history(
            date_from=date_from,
            date_to=date_to,
            cursor="cursor-1",
        )

        assert result is response
        _, called_key, method = last_call(mock_session)
        assert called_key == payout_key
        assert isinstance(method, GetPayoutHistory)
        assert method.__api_method__ == "/payout/list"
        assert method.__http_method__ == "POST"
        assert method.__api_key_type__ == "payout"
        assert method.date_from == "2026-01-02 03:04:05"
        assert method.date_to == "2026-01-03 04:05:06"
        assert method.cursor == "cursor-1"
        assert method.__query_fields__ == frozenset({"cursor"})

    async def test_services_info(
        self,
        heleket_client: HeleketClient,
        mock_session: MockSession,
        payout_key: str,
    ) -> None:
        response = object()
        mock_session.response = response

        result = await heleket_client.payout_service().services_info()

        assert result is response
        _, called_key, method = last_call(mock_session)
        assert called_key == payout_key
        assert isinstance(method, GetServicesInfo)
        assert method.__api_method__ == "/payout/services"
        assert method.__http_method__ == "POST"
        assert method.__api_key_type__ == "payout"
