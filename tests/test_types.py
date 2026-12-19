"""Response models: live-shaped payloads, aliases, validation and immutability."""

from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal

import pytest
from pydantic import ValidationError

from aioheleket.enums import PaymentStatus, StaticWalletStatus
from aioheleket.services.finance.types import Balance, Course, CurrencyBalance
from aioheleket.services.payment.methods import (
    CreatePayment,
    GetPaymentInfo,
)
from aioheleket.services.payment.types import AmlLink, Payment, PaymentHistory
from aioheleket.services.payout.types import Payout, PayoutHistory
from aioheleket.services.static_wallet.types import StaticWallet
from aioheleket.typings.base import AioheleketObject
from aioheleket.typings.schemas import QrCodeImage, Service
from tests.factories import (
    MERCHANT_ID,
    ORDER_ID,
    PAYMENT_UUID,
    PAYOUT_UUID,
    WALLET_ORDER_ID,
    WALLET_UUID,
)
from tests.payloads import (
    AML_LINK_LIST,
    BALANCE_PAYLOAD,
    COURSE_PAYLOAD,
    PAYMENT_HISTORY_PAYLOAD,
    PAYMENT_PAYLOAD,
    PAYOUT_HISTORY_PAYLOAD,
    PAYOUT_PAYLOAD,
    QR_CODE_PAYLOAD,
    SERVICE_PAYLOAD,
    STATIC_WALLET_PAYLOAD,
)

PAGINATION_PER_PAGE = 10


class TestAioheleketObject:
    def test_frozen(self) -> None:
        qr = QrCodeImage(image="base64")
        with pytest.raises(ValidationError):
            qr.image = "other"  # type: ignore[misc]

    def test_extra_fields_are_allowed(self) -> None:
        qr = QrCodeImage.model_validate({"image": "base64", "future_field": "value"})
        assert qr.future_field == "value"  # type: ignore[attr-defined]

    def test_base_config(self) -> None:
        assert AioheleketObject.model_config["frozen"] is True
        assert AioheleketObject.model_config["extra"] == "allow"
        assert AioheleketObject.model_config["use_enum_values"] is True


class TestPaymentModels:
    def test_payment_parses_live_shape(self) -> None:
        payment = Payment.model_validate(PAYMENT_PAYLOAD)
        assert payment.uuid == PAYMENT_UUID
        assert payment.order_id == ORDER_ID
        assert payment.amount == Decimal("10.50")
        assert payment.payment_status == "paid"
        assert payment.from_ == "TPayerAddress"
        assert payment.is_final is True
        assert payment.created_at == datetime(2026, 1, 1, tzinfo=timezone.utc)
        assert payment.convert is not None
        assert payment.convert.commission == Decimal("0.1")

    def test_payment_aliases_round_trip(self) -> None:
        dumped = Payment.model_validate(PAYMENT_PAYLOAD).model_dump(by_alias=True)
        assert dumped["from"] == "TPayerAddress"

    def test_payment_history_pagination(self) -> None:
        history = PaymentHistory.model_validate(PAYMENT_HISTORY_PAYLOAD)
        assert history.items == []
        assert history.paginate.count == 0
        assert history.paginate.hasPages is False
        assert history.paginate.nextCursor is None
        assert history.paginate.perPage == PAGINATION_PER_PAGE

    def test_payment_status_uses_string_values(self) -> None:
        assert PaymentStatus.PAID.value == "paid"


class TestPayoutModels:
    def test_payout_parses_live_shape(self) -> None:
        payout = Payout.model_validate(PAYOUT_PAYLOAD)
        assert payout.uuid == PAYOUT_UUID
        assert payout.amount == Decimal("15")
        assert payout.balance == Decimal("100")
        assert payout.convert is not None
        assert payout.convert.from_currency == "USDT"

    def test_payout_history_pagination(self) -> None:
        history = PayoutHistory.model_validate(PAYOUT_HISTORY_PAYLOAD)
        assert history.merchant_uuid == MERCHANT_ID
        assert history.items == []
        assert history.paginate.count == 0


class TestStaticWalletModels:
    def test_static_wallet_parses(self) -> None:
        wallet = StaticWallet.model_validate(STATIC_WALLET_PAYLOAD)
        assert wallet.uuid == WALLET_UUID
        assert wallet.order_id == WALLET_ORDER_ID
        assert wallet.network == "TRON"
        assert wallet.url == "https://pay.heleket.com/wallet"

    def test_nested_service_models(self) -> None:
        service = Service.model_validate(SERVICE_PAYLOAD)
        assert service.is_available is True
        assert service.contract_address == "TContractAddress"
        assert service.limit.min_amount == Decimal("1")
        assert service.commission.percent == Decimal("1.5")

    def test_aml_link_records(self) -> None:
        link = AmlLink.model_validate(AML_LINK_LIST[0])
        assert link.status == "init"
        assert link.link == "https://aml.heleket.com/questionnaire"

    def test_qr_code(self) -> None:
        qr = QrCodeImage.model_validate(QR_CODE_PAYLOAD)
        assert qr.image == "base64-image"


class TestFinanceModels:
    def test_balance_aliases(self) -> None:
        balance = Balance.model_validate(BALANCE_PAYLOAD)
        merchant = balance.merchant[0]
        assert isinstance(merchant, CurrencyBalance)
        assert merchant.currency_code == "USDT"
        assert merchant.crypto_balance == Decimal("100.5")
        assert merchant.usd_balance == Decimal("100.5")
        assert balance.user == []

    def test_course_alias(self) -> None:
        course = Course.model_validate(COURSE_PAYLOAD)
        assert course.from_ == "USDT"
        assert course.to == "USD"
        assert course.course == Decimal("1.0")
        assert course.model_dump(by_alias=True)["from"] == "USDT"


class TestRequestValidation:
    def test_order_id_pattern_is_validated(self) -> None:
        with pytest.raises(ValidationError):
            GetPaymentInfo(order_id="order with spaces!")

    def test_order_id_or_uuid_is_required(self) -> None:
        with pytest.raises(ValidationError, match="uuid or order_id"):
            GetPaymentInfo()

    def test_valid_order_id_or_uuid_is_accepted(self) -> None:
        assert GetPaymentInfo(order_id=ORDER_ID).order_id == ORDER_ID
        assert GetPaymentInfo(uuid=PAYMENT_UUID).uuid is not None

    def test_amount_pattern_is_validated(self) -> None:
        with pytest.raises(ValidationError):
            CreatePayment(amount="10,50", currency="USDT", order_id=ORDER_ID)

    def test_valid_amount_is_accepted(self) -> None:
        method = CreatePayment(amount="10.50", currency="USDT", order_id=ORDER_ID)
        assert method.amount == "10.50"
        assert method.currency == "USDT"
        assert method.order_id == ORDER_ID
        assert StaticWalletStatus.PAID.value == "paid"
