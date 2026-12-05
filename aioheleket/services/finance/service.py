"""Finance endpoints: balances and exchange rates."""

from typing import List

from aioheleket.exceptions import HeleketAPIError
from aioheleket.request_builder import RequestBuilder
from aioheleket.typings.aliases import CryptoCurrencyStr

from ..base_service import BaseService
from .methods import GetBalance, GetExchangeRate
from .types import Balance, BalanceResult, Course


class FinanceService(BaseService):
    """
    Service for exchange rates and merchant/user balances.

    Requires the payment API key.
    """

    def __init__(self, request_builder: RequestBuilder):
        super().__init__(request_builder=request_builder)

    async def exchange_rate(self, currency: CryptoCurrencyStr) -> List[Course]:
        """
        Retrieve current exchange rates for a currency.

        doc https://doc.heleket.hk/other/list-of-exchange-rates

        Args:
            currency: Base currency code.

        Returns:
            Exchange rates from ``currency`` to other currencies.
        """
        method = GetExchangeRate(currency=currency)
        return await self._request_builder.send_request(method)

    async def balance(self) -> Balance:
        """
        Retrieve merchant and user balances.

        doc https://doc.heleket.hk/other/balance

        Returns:
            Merchant and user balances grouped by currency.

        Raises:
            HeleketAPIError: If the response does not contain balance data.
        """
        method = GetBalance()
        response: List[BalanceResult] = await self._request_builder.send_request(method)
        try:
            balance_ = response[0].balance
        except Exception as exc:
            raise HeleketAPIError("Failed to get balance", method=method.__api_method__) from exc
        return balance_
