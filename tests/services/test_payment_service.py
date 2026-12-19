from datetime import datetime, timezone
from decimal import Decimal
from uuid import UUID, uuid4

from aioheleket import HeleketClient
from aioheleket.enums import PaymentStatus
from aioheleket.services.payment.methods import (
    CreatePayment,
    CreatePaymentRefund,
    GenerateQrCode,
    GetAmlLinks,
    GetPaymentHistory,
    GetPaymentInfo,
    ResendWebhook,
    SetDiscount,
)
from aioheleket.services.payment.methods import (
    TestWebhook as PaymentTestWebhook,
)
from aioheleket.services.payment.service import PaymentService
from tests.conftest import MockSession, last_call


class TestPaymentService:
    def test_service_return(self, heleket_client: HeleketClient) -> None:
        assert isinstance(heleket_client.payment_service(), PaymentService)

    async def test_test_webhook(
        self,
        heleket_client: HeleketClient,
        mock_session: MockSession,
        merchant_id: str,
        payment_key: str,
    ) -> None:
        response = object()
        mock_session.response = response

        result = await heleket_client.payment_service().test_webhook(
            url_callback="https://example.com/heleket/webhook",
            currency="USDT",
            network="ETH",
            status=PaymentStatus.PAID,
            order_id="order-1",
        )

        assert result is response
        called_merchant_id, called_key, method = last_call(mock_session)
        assert called_merchant_id == merchant_id
        assert called_key == payment_key
        assert isinstance(method, PaymentTestWebhook)
        assert method.__api_method__ == "/test-webhook/payment"
        assert method.__http_method__ == "POST"
        assert method.__api_key_type__ == "payment"
        assert method.order_id == "order-1"
        assert str(method.url_callback) == "https://example.com/heleket/webhook"
        assert method.currency == "USDT"
        assert method.network == "ETH"
        assert method.status == "paid"

    async def test_resend_webhook(
        self,
        heleket_client: HeleketClient,
        mock_session: MockSession,
        merchant_id: str,
        payment_key: str,
    ) -> None:
        response = object()
        mock_session.response = response

        result = await heleket_client.payment_service().resend_webhook(order_id="order-1")

        assert result is response
        called_merchant_id, called_key, method = last_call(mock_session)
        assert called_merchant_id == merchant_id
        assert called_key == payment_key
        assert isinstance(method, ResendWebhook)
        assert method.__api_method__ == "/payment/resend"
        assert method.__http_method__ == "POST"
        assert method.__api_key_type__ == "payment"
        assert method.order_id == "order-1"
        assert method.uuid is None

    async def test_create_invoice(
        self,
        heleket_client: HeleketClient,
        mock_session: MockSession,
        merchant_id: str,
        payment_key: str,
    ) -> None:
        response = object()
        mock_session.response = response
        lifetime = 600

        result = await heleket_client.payment_service().create_invoice(
            amount="10.50",
            currency="USDT",
            order_id="order-1",
            lifetime=lifetime,
            network="ETH",
            url_callback="https://example.com/heleket/webhook",
            accuracy_payment_percent="1.5",
        )

        assert result is response
        called_merchant_id, called_key, method = last_call(mock_session)
        assert called_merchant_id == merchant_id
        assert called_key == payment_key
        assert isinstance(method, CreatePayment)
        assert method.__api_method__ == "/payment"
        assert method.__http_method__ == "POST"
        assert method.__api_key_type__ == "payment"
        assert method.amount == "10.50"
        assert method.currency == "USDT"
        assert method.order_id == "order-1"
        assert method.lifetime == lifetime
        assert method.network == "ETH"
        assert str(method.url_callback) == "https://example.com/heleket/webhook"
        assert method.accuracy_payment_percent == Decimal("1.5")

    async def test_payment_info(
        self,
        heleket_client: HeleketClient,
        mock_session: MockSession,
    ) -> None:
        response = object()
        mock_session.response = response
        payment_uuid = str(uuid4())

        result = await heleket_client.payment_service().payment_info(uuid=payment_uuid)

        assert result is response
        _, _, method = last_call(mock_session)
        assert isinstance(method, GetPaymentInfo)
        assert method.__api_method__ == "/payment/info"
        assert method.__http_method__ == "POST"
        assert method.__api_key_type__ == "payment"
        assert str(method.uuid) == payment_uuid
        assert method.order_id is None

    async def test_get_aml_links(
        self,
        heleket_client: HeleketClient,
        mock_session: MockSession,
    ) -> None:
        response = object()
        mock_session.response = response

        result = await heleket_client.payment_service().get_aml_links(order_id="order-1")

        assert result is response
        _, _, method = last_call(mock_session)
        assert isinstance(method, GetAmlLinks)
        assert method.__api_method__ == "/payment/aml-links"
        assert method.__http_method__ == "POST"
        assert method.__api_key_type__ == "payment"
        assert method.order_id == "order-1"
        assert method.uuid is None

    async def test_generate_qr_code(
        self,
        heleket_client: HeleketClient,
        mock_session: MockSession,
    ) -> None:
        response = object()
        mock_session.response = response
        payment_uuid = str(uuid4())

        result = await heleket_client.payment_service().generate_qr_code(payment_uuid)

        assert result is response
        _, _, method = last_call(mock_session)
        assert isinstance(method, GenerateQrCode)
        assert method.__api_method__ == "/payment/qr"
        assert method.__http_method__ == "POST"
        assert method.__api_key_type__ == "payment"
        assert method.merchant_payment_uuid == UUID(payment_uuid)

    async def test_refund_payment_uses_payout_key(
        self,
        heleket_client: HeleketClient,
        mock_session: MockSession,
        merchant_id: str,
        payout_key: str,
    ) -> None:
        response = object()
        mock_session.response = response

        result = await heleket_client.payment_service().refund_payment(
            refund_address="refund-address",
            is_subtract=True,
            order_id="order-1",
            amount="5",
        )

        assert result is response
        called_merchant_id, called_key, method = last_call(mock_session)
        assert called_merchant_id == merchant_id
        assert called_key == payout_key
        assert isinstance(method, CreatePaymentRefund)
        assert method.__api_method__ == "/payment/refund"
        assert method.__http_method__ == "POST"
        assert method.__api_key_type__ == "payout"
        assert method.address == "refund-address"
        assert method.is_subtract is True
        assert method.order_id == "order-1"
        assert method.amount == "5"

    async def test_payment_history(
        self,
        heleket_client: HeleketClient,
        mock_session: MockSession,
    ) -> None:
        response = object()
        mock_session.response = response
        date_from = datetime(2026, 1, 2, 3, 4, 5, tzinfo=timezone.utc)
        date_to = datetime(2026, 1, 3, 4, 5, 6, tzinfo=timezone.utc)

        result = await heleket_client.payment_service().payment_history(
            date_from=date_from,
            date_to=date_to,
            cursor="cursor-1",
        )

        assert result is response
        _, _, method = last_call(mock_session)
        assert isinstance(method, GetPaymentHistory)
        assert method.__api_method__ == "/payment/list"
        assert method.__http_method__ == "POST"
        assert method.__api_key_type__ == "payment"
        assert method.date_from == "2026-01-02 03:04:05"
        assert method.date_to == "2026-01-03 04:05:06"
        assert method.cursor == "cursor-1"
        assert method.__query_fields__ == frozenset({"cursor"})

    async def test_services_info(
        self,
        heleket_client: HeleketClient,
        mock_session: MockSession,
    ) -> None:
        response = object()
        mock_session.response = response

        result = await heleket_client.payment_service().services_info()

        assert result is response
        _, _, method = last_call(mock_session)
        assert method.__api_method__ == "/payment/services"
        assert method.__http_method__ == "POST"
        assert method.__api_key_type__ == "payment"

    async def test_discount_list(
        self,
        heleket_client: HeleketClient,
        mock_session: MockSession,
    ) -> None:
        response = object()
        mock_session.response = response

        result = await heleket_client.payment_service().discount_list()

        assert result is response
        _, _, method = last_call(mock_session)
        assert method.__api_method__ == "/payment/discount/list"
        assert method.__http_method__ == "POST"
        assert method.__api_key_type__ == "payment"

    async def test_set_discount(
        self,
        heleket_client: HeleketClient,
        mock_session: MockSession,
    ) -> None:
        response = object()
        mock_session.response = response
        discount_percent = 5

        result = await heleket_client.payment_service().set_discount(
            currency="USDT",
            network="ETH",
            discount_percent=discount_percent,
        )

        assert result is response
        _, _, method = last_call(mock_session)
        assert isinstance(method, SetDiscount)
        assert method.__api_method__ == "/payment/discount/set"
        assert method.__http_method__ == "POST"
        assert method.__api_key_type__ == "payment"
        assert method.currency == "USDT"
        assert method.network == "ETH"
        assert method.discount_percent == discount_percent
