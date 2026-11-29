from typing import Optional, List

from pydantic import Field

from aioheleket.enums import Priority
from aioheleket.types.aliases import (
    PriorityStr,
    CourseSourceStr,
    CryptoCurrencyStr,
    NetworkStr,
    Currency,
)
from aioheleket.types.base import (
    PayoutHeleketMethod,
    HeleketMethodWithOrderId32OrUuid,
)
from aioheleket.validation.fields import HttpUrl255, OrderID100, Amount
from aioheleket.validation.schemas import Service
from .types import Payout, Transfer, PayoutWithdrawalAmount, PayoutHistory


class CreatePayout(PayoutHeleketMethod[Payout]):
    __api_method__ = "/payout"
    __http_method__ = "POST"
    __returning__ = Payout

    amount: Amount
    currency: Currency
    address: str
    is_subtract: bool
    order_id: OrderID100
    network: Optional[NetworkStr] = None
    url_callback: Optional[HttpUrl255] = None
    to_currency: Optional[CryptoCurrencyStr] = None
    course_source: Optional[CourseSourceStr] = None
    from_currency: Optional[str] = None
    priority: PriorityStr = Field(Priority.RECOMMENDED, validate_default=True)
    memo: Optional[str] = Field(None, min_length=1, max_length=30)


class CreatePayoutWithdrawalAmount(PayoutHeleketMethod[PayoutWithdrawalAmount]):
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
    __http_method__ = "POST"
    __returning__ = Transfer

    currency: CryptoCurrencyStr
    amount: Amount


class TransferToPersonal(_Transfer):
    __api_method__ = "/transfer/to-personal"


class TransferToBusiness(_Transfer):
    __api_method__ = "/transfer/to-business"


class GetPayoutHistory(PayoutHeleketMethod[PayoutHistory]):
    __api_method__ = "/payout/list"
    __http_method__ = "POST"
    __returning__ = PayoutHistory

    date_from: Optional[str] = None
    date_to: Optional[str] = None


class GetPayoutInfo(
    PayoutHeleketMethod[Payout],
    HeleketMethodWithOrderId32OrUuid,
):
    __api_method__ = "/payout/info"
    __http_method__ = "POST"
    __returning__ = Payout


class GetServicesInfo(PayoutHeleketMethod[List[Service]]):
    __api_method__ = "/payout/services"
    __http_method__ = "POST"
    __returning__ = List[Service]
