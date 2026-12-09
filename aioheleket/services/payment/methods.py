"""API methods for the payment service."""

from decimal import Decimal
from typing import Any, List, Optional

from pydantic import UUID4, EmailStr, Field, HttpUrl

from aioheleket.enums import PaymentStatus
from aioheleket.typings.aliases import (
    CourseSourceStr,
    CryptoCurrencyStr,
    Currency,
    NetworkStr,
    PaymentStatusStr,
    ThemeStr,
)
from aioheleket.typings.base import (
    HeleketMethodWithOrderIdOrUuid,
    PaymentHeleketMethod,
    PayoutHeleketMethod,
)
from aioheleket.typings.fields import Amount, OrderID
from aioheleket.typings.schemas import QrCodeImage, Service

from .types import (
    AmlLink,
    Discount,
    Payment,
    PaymentHistory,
    ShortCurrencyInfo,
)


class CreatePayment(PaymentHeleketMethod[Payment]):
    """
    Create an invoice.

    ``POST /payment``
    """

    __api_method__ = "/payment"
    __http_method__ = "POST"
    __returning__ = Payment

    amount: Amount
    currency: Currency
    order_id: OrderID
    network: Optional[NetworkStr] = None
    url_return: Optional[HttpUrl] = None
    url_success: Optional[HttpUrl] = None
    url_callback: Optional[HttpUrl] = None
    is_payment_multiple: bool = True
    lifetime: int = 3600
    to_currency: Optional[CryptoCurrencyStr] = None
    subtract: int = 0
    accuracy_payment_percent: Decimal = Decimal("0")
    additional_data: Optional[str] = None
    currencies: Optional[List[ShortCurrencyInfo]] = None
    except_currencies: Optional[List[ShortCurrencyInfo]] = None
    course_source: Optional[CourseSourceStr] = None
    from_referral_code: Optional[str] = None
    discount_percent: Optional[int] = None
    is_refresh: bool = False
    payer_email: Optional[EmailStr] = None
    theme: Optional[ThemeStr] = None


class CreatePaymentRefund(
    PayoutHeleketMethod[List[Any]],
    HeleketMethodWithOrderIdOrUuid,
):
    """
    Refund a payment using the payout API key.

    ``POST /payment/refund``
    """

    __api_method__ = "/payment/refund"
    __http_method__ = "POST"
    __returning__ = List[Any]

    address: str
    is_subtract: bool
    amount: Optional[Amount] = None


class GetAmlLinks(
    PaymentHeleketMethod[List[AmlLink]],
    HeleketMethodWithOrderIdOrUuid,
):
    """
    Get AML questionnaire links for an invoice.

    ``POST /payment/aml-links``
    """

    __api_method__ = "/payment/aml-links"
    __http_method__ = "POST"
    __returning__ = List[AmlLink]


class GetPaymentInfo(
    PaymentHeleketMethod[Payment],
    HeleketMethodWithOrderIdOrUuid,
):
    """
    Get invoice information.

    ``POST /payment/info``
    """

    __api_method__ = "/payment/info"
    __http_method__ = "POST"
    __returning__ = Payment


class GenerateQrCode(PaymentHeleketMethod[QrCodeImage]):
    """Generate a QR code for an invoice address.

    ``POST /payment/qr``
    """

    __api_method__ = "/payment/qr"
    __http_method__ = "POST"
    __returning__ = QrCodeImage

    merchant_payment_uuid: UUID4


class GetPaymentHistory(PaymentHeleketMethod[PaymentHistory]):
    """Get invoice history.

    ``POST /payment/list``
    """

    __api_method__ = "/payment/list"
    __http_method__ = "POST"
    __returning__ = PaymentHistory
    __query_fields__ = frozenset({"cursor"})

    date_from: Optional[str] = None
    date_to: Optional[str] = None
    cursor: Optional[str] = None


class GetServicesInfo(PaymentHeleketMethod[List[Service]]):
    """
    Get available payment services.

    ``POST /payment/services``
    """

    __api_method__ = "/payment/services"
    __http_method__ = "POST"
    __returning__ = List[Service]


class GetDiscountListInfo(PaymentHeleketMethod[List[Discount]]):
    """
    Get configured payment discounts.

    ``POST /payment/discount/list``
    """

    __api_method__ = "/payment/discount/list"
    __http_method__ = "POST"
    __returning__ = List[Discount]


class SetDiscount(PaymentHeleketMethod[Discount]):
    """
    Set a discount for a payment method.

    ``POST /payment/discount/set``
    """

    __api_method__ = "/payment/discount/set"
    __http_method__ = "POST"
    __returning__ = Discount

    network: NetworkStr
    currency: CryptoCurrencyStr
    discount_percent: int = 0


class TestWebhook(PaymentHeleketMethod[List[Any]]):
    __api_method__ = "/test-webhook/payment"
    __http_method__ = "POST"
    __returning__ = List[Any]

    order_id: Optional[OrderID] = None
    uuid: Optional[UUID4] = None
    url_callback: HttpUrl
    currency: CryptoCurrencyStr
    network: NetworkStr
    status: PaymentStatusStr = Field(default=PaymentStatus.PAID, validate_default=True)


class ResendWebhook(PaymentHeleketMethod[List[Any]]):
    __api_method__ = "/payment/resend"
    __http_method__ = "POST"
    __returning__ = List[Any]

    order_id: Optional[OrderID] = None
    uuid: Optional[UUID4] = None
