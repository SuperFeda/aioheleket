from decimal import Decimal

import pytest

from aioheleket import HeleketClient
from aioheleket.exceptions import HeleketAPIError
from aioheleket.services.finance.methods import GetBalance, GetExchangeRate
from aioheleket.services.finance.service import FinanceService
from aioheleket.services.finance.types import Balance, BalanceResult, Course
from aioheleket.session import AiohttpSession
from tests.conftest import MockSession, last_call


class TestFinanceService:
    def test_service_return(self, heleket_client: HeleketClient) -> None:
        assert isinstance(heleket_client.finance_service(), FinanceService)

    @pytest.mark.parametrize("currency", ["BTC", "ETH", "USDT", "POL", "TRX", "DAI"])
    async def test_exchange_rate(
        self,
        heleket_client: HeleketClient,
        mock_session: MockSession,
        session: AiohttpSession,
        merchant_id: str,
        payment_key: str,
        currency: str,
    ) -> None:
        response = [Course.model_validate({"from": currency, "to": "USDT", "course": "1.5"})]
        mock_session.response = response

        result = await heleket_client.finance_service().exchange_rate(currency)

        assert result == response
        called_merchant_id, called_key, method = last_call(mock_session)
        assert called_merchant_id == merchant_id
        assert called_key == payment_key
        assert isinstance(method, GetExchangeRate)
        assert method.currency == currency
        assert method.__http_method__ == "GET"
        assert method.__api_key_type__ == "payment"
        assert method.__path_fields__ == frozenset({"currency"})
        assert session._build_url(method) == f"{session._api_url.rstrip('/')}/exchange-rate/{currency}/list"
        assert session._build_payload(method) == {}

    async def test_balance(
        self,
        heleket_client: HeleketClient,
        mock_session: MockSession,
        merchant_id: str,
        payment_key: str,
    ) -> None:
        balance = Balance.model_validate(
            {
                "merchant": [
                    {"currency_code": "USDT", "balance": "100.5", "balance_usd": "100.5", "uuid": "merchant-wallet"}
                ],
                "user": [{"currency_code": "BTC", "balance": "0.001", "uuid": "user-wallet"}],
            }
        )
        mock_session.response = [BalanceResult(balance=balance)]

        result = await heleket_client.finance_service().balance()

        assert result == balance
        assert result.merchant[0].crypto_balance == Decimal("100.5")
        assert result.merchant[0].usd_balance == Decimal("100.5")
        assert result.user[0].usd_balance is None
        called_merchant_id, called_key, method = last_call(mock_session)
        assert called_merchant_id == merchant_id
        assert called_key == payment_key
        assert isinstance(method, GetBalance)
        assert method.__http_method__ == "POST"
        assert method.__api_key_type__ == "payment"

    async def test_balance_without_result_raises_api_error(
        self,
        heleket_client: HeleketClient,
        mock_session: MockSession,
    ) -> None:
        mock_session.response = []
        with pytest.raises(HeleketAPIError, match="Failed to get balance"):
            await heleket_client.finance_service().balance()
