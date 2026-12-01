from typing import List

from aioheleket.typings.aliases import CryptoCurrencyStr
from aioheleket.typings.base import PaymentHeleketMethod

from .types import BalanceResult, Course


class GetExchangeRate(PaymentHeleketMethod[List[Course]]):
    __api_method__ = "/exchange-rate/{currency}/list"
    __http_method__ = "GET"
    __returning__ = List[Course]
    __path_fields__ = frozenset({"currency"})

    currency: CryptoCurrencyStr


class GetBalance(PaymentHeleketMethod[List[BalanceResult]]):
    __api_method__ = "/balance"
    __http_method__ = "POST"
    __returning__ = List[BalanceResult]
