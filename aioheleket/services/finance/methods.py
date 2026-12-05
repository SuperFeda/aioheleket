"""API methods for the finance service."""

from typing import List

from aioheleket.typings.aliases import CryptoCurrencyStr
from aioheleket.typings.base import PaymentHeleketMethod

from .types import BalanceResult, Course


class GetExchangeRate(PaymentHeleketMethod[List[Course]]):
    """
    Get exchange rates for a currency.

    ``GET /exchange-rate/{currency}/list``
    """

    __api_method__ = "/exchange-rate/{currency}/list"
    __http_method__ = "GET"
    __returning__ = List[Course]
    __path_fields__ = frozenset({"currency"})

    currency: CryptoCurrencyStr


class GetBalance(PaymentHeleketMethod[List[BalanceResult]]):
    """
    Get merchant and user balances.

    ``POST /balance``
    """

    __api_method__ = "/balance"
    __http_method__ = "POST"
    __returning__ = List[BalanceResult]
