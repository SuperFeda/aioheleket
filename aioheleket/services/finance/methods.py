from typing import List

from aioheleket.types.aliases import CryptoCurrencyStr
from aioheleket.types.base import PaymentHeleketMethod

from .types import BalanceResult, Course


class GetExchangeRate(PaymentHeleketMethod[List[Course]]):
    __api_method__ = "/exchange-rate/{currency}/list"
    __http_method__ = "GET"
    __returning__ = List[Course]

    currency: CryptoCurrencyStr


class GetBalance(PaymentHeleketMethod[List[BalanceResult]]):
    __api_method__ = "/balance"
    __http_method__ = "POST"
    __returning__ = List[BalanceResult]
