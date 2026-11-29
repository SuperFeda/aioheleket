from types import TracebackType
from typing import Optional, Type, TypeVar, Union

from aioheleket.request_builder import RequestBuilder
from aioheleket.session import AiohttpSession, SessionConfig
from aioheleket.services import (
    PaymentService,
    StaticWalletService,
    FinanceService,
    PayoutService,
)
from .base import BaseSession, API_URL

PaymentKeyServices = TypeVar(
    "PaymentKeyServices", PaymentService, FinanceService, StaticWalletService
)
PayoutKeyServices = TypeVar("PayoutKeyServices", bound=PayoutService)


class HeleketClient:
    """
    Base client for interacting with the Heleket API.

    This class provides access to specialized services, each handling a specific Heleket entity.
    Available services include payments, payouts, static wallets, and finance (for exchange rates and balances).

    Initialize the class with a mandatory merchant_id. Note that each service requires its corresponding API key:
        - payment(), static_wallet_service(), finance() => payment_api_key
        - payout() => payout_api_key
    """

    def __init__(
        self,
        merchant_id: str,
        payment_api_key: Union[str, None] = None,
        payout_api_key: Union[str, None] = None,
        session: Optional[BaseSession] = None,
        session_config: Optional[SessionConfig] = None,
        api_url: Optional[str] = None,
    ) -> None:
        if not merchant_id:
            raise ValueError("Merchant ID is empty")

        self.__merchant_id = merchant_id
        self.__payment_api_key = payment_api_key
        self.__payout_api_key = payout_api_key

        self._config: SessionConfig = session_config or SessionConfig()
        self._owns_session = session is None
        self._session: Optional[BaseSession] = session

        self._api_url: str = api_url or API_URL

        self._static_wallet_service: Optional[StaticWalletService] = None
        self._payout_service: Optional[PayoutService] = None
        self._payment_service: Optional[PaymentService] = None
        self._finance_service: Optional[FinanceService] = None
        self._request_builder: Optional[RequestBuilder] = None

    async def __aenter__(self) -> "HeleketClient":
        self._get_session()
        return self

    async def __aexit__(
        self,
        exc_type: Optional[Type[BaseException]],
        exc_val: Optional[BaseException],
        exc_tb: Optional[TracebackType],
    ) -> None:
        await self.close_session()

    def payment_service(self) -> PaymentService:
        """Getting payment service"""
        if not self.__payment_api_key:
            raise ValueError("To get payment service, you need an payment API key.")
        if self._payment_service is None:
            self._payment_service = PaymentService(self._get_request_builder())
        return self._payment_service

    def finance_service(self) -> FinanceService:
        """Getting finance service"""
        if not self.__payment_api_key:
            raise ValueError("To get finance service, you need an payment API key.")
        if self._finance_service is None:
            self._finance_service = FinanceService(self._get_request_builder())
        return self._finance_service

    def static_wallet_service(self) -> StaticWalletService:
        """Getting static wallet service"""
        if not self.__payment_api_key:
            raise ValueError("To get static wallet service, you need an payment API key.")
        if self._static_wallet_service is None:
            self._static_wallet_service = StaticWalletService(self._get_request_builder())
        return self._static_wallet_service

    def payout_service(self) -> PayoutService:
        """Getting payout service"""
        if not self.__payout_api_key:
            raise ValueError("To get payout service, you need an payout API key.")
        if self._payout_service is None:
            self._payout_service = PayoutService(self._get_request_builder())
        return self._payout_service

    def _get_request_builder(self) -> RequestBuilder:
        if self._request_builder is None:
            rb = RequestBuilder(
                session=self._get_session(),
                payment_key=self.__payment_api_key,
                payout_key=self.__payout_api_key,
                merchant_id=self.__merchant_id,
            )
            self._request_builder = rb
        return self._request_builder

    def _get_session(self) -> BaseSession:
        if self._session is None:
            self._session = AiohttpSession(config=self._config, api_url=self._api_url)
        return self._session

    async def close_session(self) -> None:
        if self._session is not None and self._owns_session is True:
            await self._session.close()
            self._session = None
            self._static_wallet_service = None
            self._finance_service = None
            self._payment_service = None
            self._payout_service = None
            self._request_builder = None
