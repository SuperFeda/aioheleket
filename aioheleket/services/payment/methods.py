from decimal import Decimal
from typing import Any, List, Optional

from pydantic import UUID4, EmailStr, Field

from aioheleket.typings.aliases import (
    CourseSourceStr,
    CryptoCurrencyStr,
    Currency,
    NetworkStr,
    ThemeStr,
)
from aioheleket.typings.base import (
    HeleketMethodWithOrderId128OrUuid,
    PaymentHeleketMethod,
    PayoutHeleketMethod,
)
from aioheleket.typings.fields import Amount, HttpUrl255, OrderID128
from aioheleket.typings.schemas import QrCodeImage, Service

from .types import (
    AmlLink,
    Discount,
    Payment,
    PaymentHistory,
    ShortCurrencyInfo,
)


class CreatePayment(PaymentHeleketMethod[Payment]):
    __api_method__ = "/payment"
    __http_method__ = "POST"
    __returning__ = Payment

    amount: Amount
    currency: Currency
    order_id: OrderID128
    network: Optional[NetworkStr] = None
    url_return: Optional[HttpUrl255] = None
    url_success: Optional[HttpUrl255] = None
    url_callback: Optional[HttpUrl255] = None
    is_payment_multiple: bool = True
    lifetime: int = Field(3600, ge=300, le=43200)
    to_currency: Optional[CryptoCurrencyStr] = None
    subtract: int = Field(0, ge=0, le=100)
    accuracy_payment_percent: Decimal = Field(Decimal("0"), ge=0, le=5)
    additional_data: Optional[str] = Field(None, max_length=255)
    currencies: Optional[List[ShortCurrencyInfo]] = None
    except_currencies: Optional[List[ShortCurrencyInfo]] = None
    course_source: Optional[CourseSourceStr] = None
    from_referral_code: Optional[str] = None
    discount_percent: Optional[int] = Field(None, ge=-99, le=100)
    is_refresh: bool = False
    payer_email: Optional[EmailStr] = None
    theme: Optional[ThemeStr] = None


class CreatePaymentRefund(
    PayoutHeleketMethod[List[Any]],
    HeleketMethodWithOrderId128OrUuid,
):
    """
    Attributes:
        address (str): The address to which the refund should be made
        is_subtract (bool): Whether to take a commission from the merchant's balance or from the refund amount:
            true - take the commission from merchant balance.
            false - reduce the refundable amount by the commission amount.
        uuid (str): Invoice uuid
        order_id (str): Invoice order ID
        amount (str): Refund amount
    """

    __api_method__ = "/payment/refund"
    __http_method__ = "POST"
    __returning__ = List[Any]

    address: str
    is_subtract: bool
    amount: Optional[Amount] = Field(None, max_length=40)


class GetAmlLinks(
    PaymentHeleketMethod[List[AmlLink]],
    HeleketMethodWithOrderId128OrUuid,
):
    __api_method__ = "/payment/aml-links"
    __http_method__ = "POST"
    __returning__ = List[AmlLink]


class GetPaymentInfo(
    PaymentHeleketMethod[Payment],
    HeleketMethodWithOrderId128OrUuid,
):
    __api_method__ = "/payment/info"
    __http_method__ = "POST"
    __returning__ = Payment


class GenerateQrCode(PaymentHeleketMethod[QrCodeImage]):
    __api_method__ = "/payment/qr"
    __http_method__ = "POST"
    __returning__ = QrCodeImage

    merchant_payment_uuid: UUID4


class GetPaymentHistory(PaymentHeleketMethod[PaymentHistory]):
    __api_method__ = "/payment/list"
    __http_method__ = "POST"
    __returning__ = PaymentHistory
    __query_fields__ = frozenset({"cursor"})

    date_from: Optional[str] = None
    date_to: Optional[str] = None
    cursor: Optional[str] = None


class GetServicesInfo(PaymentHeleketMethod[List[Service]]):
    __api_method__ = "/payment/services"
    __http_method__ = "POST"
    __returning__ = List[Service]


class GetDiscountListInfo(PaymentHeleketMethod[List[Discount]]):
    __api_method__ = "/payment/discount/list"
    __http_method__ = "POST"
    __returning__ = List[Discount]


class SetDiscount(PaymentHeleketMethod[Discount]):
    __api_method__ = "/payment/discount/set"
    __http_method__ = "POST"
    __returning__ = Discount

    network: NetworkStr
    currency: CryptoCurrencyStr
    discount_percent: int = Field(0, ge=-99, le=100)
