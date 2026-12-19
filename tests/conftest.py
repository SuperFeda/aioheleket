from __future__ import annotations

from typing import Any, List, Optional, Tuple, Union, cast

import pytest
from faker import Faker

from aioheleket import HeleketClient
from aioheleket.session import AiohttpSession
from aioheleket.typings.base import (
    BaseSession,
    HeleketMethod,
    HeleketResponse,
)

from .factories import MERCHANT_ID, PAYMENT_KEY, PAYOUT_KEY, SEED


class MockSession(BaseSession):
    """In-memory session that records calls and returns pre-configured responses."""

    def __init__(self, response: Any = None) -> None:
        self.response = response
        self.calls: List[Tuple[str, Optional[str], HeleketMethod[Any]]] = []
        self.closed = False

    async def send_request(
        self,
        merchant_id: str,
        payout_key: Union[str, None],
        payment_key: Union[str, None],
        method: HeleketMethod[HeleketResponse],
    ) -> HeleketResponse:
        key = payment_key if method.__api_key_type__ == "payment" else payout_key
        self.calls.append((merchant_id, key, method))

        if isinstance(self.response, Exception):
            raise self.response

        return cast(HeleketResponse, self.response)

    async def close(self) -> None:
        self.closed = True


def last_call(mock_session: MockSession) -> Tuple[str, Optional[str], HeleketMethod[Any]]:
    assert mock_session.calls
    return mock_session.calls[-1]


@pytest.fixture(scope="session")
def faker_seed() -> int:
    return SEED


@pytest.fixture(scope="session")
def fake() -> Faker:
    instance = Faker()
    Faker.seed(SEED)
    return instance


@pytest.fixture
def merchant_id() -> str:
    return MERCHANT_ID


@pytest.fixture
def payment_key() -> str:
    return PAYMENT_KEY


@pytest.fixture
def payout_key() -> str:
    return PAYOUT_KEY


@pytest.fixture
def mock_session() -> MockSession:
    return MockSession()


@pytest.fixture
def session() -> AiohttpSession:
    return AiohttpSession()


@pytest.fixture
def heleket_client(
    mock_session: MockSession,
    merchant_id: str,
    payment_key: str,
    payout_key: str,
) -> HeleketClient:
    return HeleketClient(
        merchant_id=merchant_id,
        payout_api_key=payout_key,
        payment_api_key=payment_key,
        session=mock_session,
    )
