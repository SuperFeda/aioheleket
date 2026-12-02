from typing import List

from aioheleket.exceptions import HeleketAPIError
from aioheleket.request_builder import RequestBuilder
from aioheleket.typings.aliases import CryptoCurrencyStr

from ..base_service import BaseService
from .methods import GetBalance, GetExchangeRate
from .types import Balance, BalanceResult, Course


class FinanceService(BaseService):
    def __init__(self, request_builder: RequestBuilder):
        super().__init__(request_builder=request_builder)

    async def exchange_rate(self, currency: CryptoCurrencyStr) -> List[Course]:
        """
        Retrieves current exchange rates for the specified currency.

        doc https://doc.heleket.com/en/other/list-of-exchange-rates

        :param currency: The base currency for which exchange rates are requested.

        :return: List of Course objects containing exchange rate information.
        """
        method = GetExchangeRate(currency=currency)
        return await self._request_builder.send_request(method)

    async def balance(self) -> Balance:
        """
        Get user and merchant balance

        doc https://doc.heleket.com/en/other/balance
        """
        method = GetBalance()
        response: List[BalanceResult] = await self._request_builder.send_request(method)
        try:
            balance_ = response[0].balance
        except Exception as exc:
            raise HeleketAPIError("Failed to get balance", method=method.__api_method__) from exc
        return balance_
