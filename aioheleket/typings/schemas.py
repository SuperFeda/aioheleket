"""Response schemas shared by several Heleket endpoints."""

from __future__ import annotations

from decimal import Decimal
from typing import Optional

from aioheleket.typings.base import AioheleketObject


class QrCodeImage(AioheleketObject):
    """
    QR code image returned by the API.

    Attributes:
        image: Base64-encoded QR code image.
    """

    image: str


class ServiceLimit(AioheleketObject):
    """
    Represents the payment amount limits for a service.

    This class defines the minimum and maximum amounts that can be paid using a particular payment method or currency.

    Attributes:
        min_amount: The minimum amount available for payment.
        max_amount: The maximum amount available for payment.
    """

    min_amount: Decimal
    max_amount: Decimal


class ServiceCommission(AioheleketObject):
    """
    Represents the commission structure for a payment service.

    Attributes:
        fee_amount: Fixed commission amount.
        percent: Percentage commission fee for Heleket payment.
    """

    fee_amount: Decimal
    percent: Decimal


class Service(AioheleketObject):
    """
    Information about a payment service.

    Attributes:
        network: Blockchain network code.
        currency: Currency code.
        contract_address: Token contract address, when applicable.
        is_available: Indicates whether the payment method is available (true) or not (false).
        limit: Payment amount limits for this service.
        commission: Commission fees applied to transactions using this service.
    """

    network: str
    currency: str
    contract_address: Optional[str] = None
    is_available: bool
    limit: ServiceLimit
    commission: ServiceCommission


class Pagination(AioheleketObject):
    """
    Pagination metadata.

    Attributes:
        count: Number of items on the current page.
        hasPages: Whether there are enough items to split into multiple pages.
        nextCursor: Cursor for retrieving the next page. ``None`` if this is the last page.
        previousCursor: Cursor for retrieving the previous page. ``None`` if this is the first page.
        perPage: Maximum number of items that can be returned per page.
    """

    count: int
    hasPages: bool
    nextCursor: Optional[str]
    previousCursor: Optional[str]
    perPage: int
