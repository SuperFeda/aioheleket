from datetime import datetime, timezone
from uuid import UUID

import pytest
from faker import Faker

from aioheleket.enums import CryptoCurrency
from aioheleket.services.finance.methods import GetExchangeRate
from aioheleket.services.payout.methods import GetPayoutHistory
from aioheleket.services.static_wallet.methods import GenerateQrCode
from aioheleket.session import AiohttpSession


class TestBodyBuild:
    def test_path_field_is_excluded(self, session: AiohttpSession, fake: Faker) -> None:
        wallet_address_uuid = fake.uuid4()
        method = GenerateQrCode(wallet_address_uuid=UUID(wallet_address_uuid))
        body = session._build_payload(method)
        assert body == {"wallet_address_uuid": wallet_address_uuid}

    def test_query_field_is_excluded(self, session: AiohttpSession, fake: Faker) -> None:
        cursor = fake.password(length=50, special_chars=False)
        date_from = datetime(day=1, month=8, year=2026, tzinfo=timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
        method = GetPayoutHistory(date_from=date_from, cursor=cursor)
        body = session._build_payload(method)
        assert "cursor" not in body
        assert body == {"date_from": date_from}

    def test_no_body_fields_serializes_to_empty_dict(self, session: AiohttpSession) -> None:
        method = GetExchangeRate(currency="ETH")
        body = session._build_payload(method)
        assert "currency" not in body
        assert body == {}


class TestPathBuild:
    @pytest.mark.parametrize(
        "currency",
        [
            "BTC",
            "ETH",
            "USDT",
            CryptoCurrency.POL,
            CryptoCurrency.TON,
            CryptoCurrency.TRX,
        ],
    )
    def test_exchange_rate_path(self, session: AiohttpSession, currency: str) -> None:
        method = GetExchangeRate(currency=currency)
        value = currency.value if isinstance(currency, CryptoCurrency) else currency

        body = session._build_payload(method)
        url = session._build_url(method)

        assert url == f"{session._api_url.rstrip('/')}/exchange-rate/{value}/list"
        assert body == {}


class TestQueryBuild:
    def test_cursor_is_sent_as_query(self, session: AiohttpSession, fake: Faker) -> None:
        cursor = fake.password(length=50, special_chars=False)
        date_from = datetime(day=1, month=8, year=2026, tzinfo=timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
        method = GetPayoutHistory(date_from=date_from, cursor=cursor)

        body = session._build_payload(method)
        query = session._build_query(method)

        assert "cursor" not in body
        assert body == {"date_from": date_from}
        assert method.__query_fields__ == frozenset({"cursor"})
        assert query == {"cursor": cursor}
