from aioheleket.request_builder import RequestBuilder
from aioheleket.types.aliases import CryptoCurrencyStr

from .types import Balance, BalanceResult, Course
from .methods import GetBalance, GetExchangeRate
from ..base_service import BaseService

from typing import List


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
        return response[0].balance
