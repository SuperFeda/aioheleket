"""API methods for the payout service."""

from typing import Any, List, Optional

from pydantic import UUID4, Field, HttpUrl

from aioheleket.enums import PayoutStatus, Priority
from aioheleket.typings.aliases import (
    CourseSourceStr,
    CryptoCurrencyStr,
    Currency,
    NetworkStr,
    PayoutStatusStr,
    PriorityStr,
)
from aioheleket.typings.base import (
    HeleketMethodWithOrderIdOrUuid,
    PaymentHeleketMethod,
    PayoutHeleketMethod,
)
from aioheleket.typings.fields import Amount, OrderID
from aioheleket.typings.schemas import Service

from .types import Payout, PayoutHistory, PayoutWithdrawalAmount, Transfer


class CreatePayout(PayoutHeleketMethod[Payout]):
    """
    Create a payout.

    ``POST /payout``
    """

    __api_method__ = "/payout"
    __http_method__ = "POST"
    __returning__ = Payout

    amount: Amount
    currency: Currency
    address: str
    is_subtract: bool
    order_id: OrderID
    network: Optional[NetworkStr] = None
    url_callback: Optional[HttpUrl] = None
    to_currency: Optional[CryptoCurrencyStr] = None
    course_source: Optional[CourseSourceStr] = None
    from_currency: Optional[str] = None
    priority: PriorityStr = Field(Priority.RECOMMENDED, validate_default=True)
    memo: Optional[str] = None


class CreatePayoutWithdrawalAmount(PayoutHeleketMethod[PayoutWithdrawalAmount]):
    """
    Calculate a payout amount before creating it.

    ``POST /payout/calc``
    """

    __api_method__ = "/payout/calc"
    __http_method__ = "POST"
    __returning__ = PayoutWithdrawalAmount

    amount: Amount
    address: str
    currency: Currency
    is_subtract: bool
    to_currency: Optional[CryptoCurrencyStr] = None
    network: Optional[NetworkStr] = None
    course_source: Optional[CourseSourceStr] = None
    priority: PriorityStr = Field(Priority.RECOMMENDED, validate_default=True)


class _Transfer(PayoutHeleketMethod[Transfer]):
    """Base class for transfers between business and personal wallets."""

    __http_method__ = "POST"
    __returning__ = Transfer

    currency: CryptoCurrencyStr
    amount: Amount


class TransferToPersonal(_Transfer):
    """
    Transfer funds from the business wallet to the personal wallet.

    ``POST /transfer/to-personal``
    """

    __api_method__ = "/transfer/to-personal"


class TransferToBusiness(_Transfer):
    """
    Transfer funds from the personal wallet to the business wallet.

    ``POST /transfer/to-business``
    """

    __api_method__ = "/transfer/to-business"


class GetPayoutHistory(PayoutHeleketMethod[PayoutHistory]):
    """
    Get payout history.

    ``POST /payout/list``
    """

    __api_method__ = "/payout/list"
    __http_method__ = "POST"
    __returning__ = PayoutHistory
    __query_fields__ = frozenset({"cursor"})

    date_from: Optional[str] = None
    date_to: Optional[str] = None
    cursor: Optional[str] = None


class GetPayoutInfo(
    PayoutHeleketMethod[Payout],
    HeleketMethodWithOrderIdOrUuid,
):
    """
    Get payout information.

    ``POST /payout/info``
    """

    __api_method__ = "/payout/info"
    __http_method__ = "POST"
    __returning__ = Payout


class GetServicesInfo(PayoutHeleketMethod[List[Service]]):
    """
    Get available payout services.

    ``POST /payout/services``
    """

    __api_method__ = "/payout/services"
    __http_method__ = "POST"
    __returning__ = List[Service]


class TestWebhook(PaymentHeleketMethod[List[Any]]):
    __api_method__ = "/test-webhook/payout"
    __http_method__ = "POST"
    __returning__ = List[Any]

    order_id: Optional[OrderID] = None
    uuid: Optional[UUID4] = None
    url_callback: HttpUrl
    currency: CryptoCurrencyStr
    network: NetworkStr
    status: PayoutStatusStr = Field(default=PayoutStatus.PAID, validate_default=True)
