from __future__ import annotations

from decimal import Decimal
from typing import Optional, Union

from pydantic import UUID4, Field, HttpUrl

from aioheleket.enums import PaymentStatus, PayoutStatus, StaticWalletStatus
from aioheleket.typings.aliases import CryptoCurrencyStr, NetworkStr
from aioheleket.typings.base import AioheleketObject
from aioheleket.validation.fields import OrderID32


class QrCodeImage(AioheleketObject):
    """

    Attributes:
        image (str): Base64 encode QR-code image
    """

    image: str


class TestWebhook(AioheleketObject):
    url_callback: HttpUrl = Field(min_length=6, max_length=150)
    currency: CryptoCurrencyStr
    network: NetworkStr
    status: Union[str, PaymentStatus, PayoutStatus, StaticWalletStatus] = Field(
        PaymentStatus.PAID, validate_default=True
    )
    order_id: Optional[OrderID32] = None
    uuid: Optional[UUID4] = None


class ServiceLimit(AioheleketObject):
    """
    Represents the payment amount limits for a service.

    This class defines the minimum and maximum amounts that can be paid using a particular payment method or currency.

    Attributes:
        min_amount (Decimal): The minimum amount available for payment.
        max_amount (Decimal): The maximum amount available for payment.
    """

    min_amount: Decimal
    max_amount: Decimal


class ServiceCommission(AioheleketObject):
    """
    Represents the commission structure for a payment service.

    This class defines the fee structure applied to transactions, including
    both fixed and percentage-based fees.

    Attributes:
        fee_amount (Decimal): Fixed commission amount.
        percent (Decimal): Percentage commission fee for Heleket payment.
    """

    fee_amount: Decimal
    percent: Decimal


class Service(AioheleketObject):
    """
    This class contains comprehensive information about a payment method including
    blockchain network details, currency specifications, availability status,
    transaction limits, and commission fees.

    Attributes:
        network (str): Blockchain network code.
        currency (str): Currency code.
        contract_address (str):
        is_available (bool): Indicates whether the payment method is available (true) or not (false).
        limit (ServiceLimit): Payment amount limits for this service.
        commission (ServiceCommission): Commission fees applied to transactions using this service.
    """

    network: str
    currency: str
    contract_address: Optional[str] = None
    is_available: bool
    limit: ServiceLimit
    commission: ServiceCommission


class Pagination(AioheleketObject):
    """
    This class contains information about the current page, navigation cursors, and pagination limits.

    Attributes:
        count (int): Number of items on the current page.
        hasPages (bool): Whether there are enough items to split into multiple pages.
        nextCursor (Optional[str]): Cursor for retrieving the next page. ``None`` if this is the last page.
        previousCursor (Optional[str]): Cursor for retrieving the previous page. ``None`` if this is the first page.
        perPage (int): Maximum number of items that can be returned per page.
    """

    count: int
    hasPages: bool
    nextCursor: Optional[str]
    previousCursor: Optional[str]
    perPage: int
