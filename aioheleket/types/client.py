from asyncio import Lock
from types import TracebackType
from typing import Optional, Type, TypeGuard, TypeVar, Union

from aiohttp import ClientSession, ClientTimeout, TCPConnector

from aioheleket.request_builder import RequestBuilder
from aioheleket.services import FinanceService, PaymentService, PayoutService, StaticWalletService
from aioheleket.validation.schemas import RequestConfig

PaymentKeyServices = TypeVar(
    "PaymentKeyServices", PaymentService, StaticWalletService, FinanceService
)
PayoutKeyServices = TypeVar("PayoutKeyServices", bound=PayoutService)


class HeleketClient:
    """
    Base client for interacting with the Heleket API.

    This class provides access to specialized services, each handling a specific Heleket entity. Available services include payments, payouts, static wallets, and finance (for exchange rates and balances).

    Initialize the class with a mandatory merchant_id. Note that each service requires its corresponding API key:
        - payment_service(), static_wallet_service(), finance_service() => payment_api_key
        - payout_service() => payout_api_key
    """

    def __init__(
        self,
        merchant_id: str,
        payment_api_key: Union[str, None] = None,
        payout_api_key: Union[str, None] = None,
        config: Optional[RequestConfig] = None,
    ) -> None:
        if not merchant_id:
            raise ValueError("Merchant ID is empty")

        self.__merchant_id = merchant_id
        self.__payment_api_key = payment_api_key
        self.__payout_api_key = payout_api_key

        self._config: RequestConfig = config or RequestConfig()

        self._session_lock: Lock = Lock()
        self._session: Optional[ClientSession] = None

        self._payment_service: Optional[PaymentService] = None
        self._payout_service: Optional[PayoutService] = None
        self._static_wallet_service: Optional[StaticWalletService] = None
        self._finance_service: Optional[FinanceService] = None

    async def __aenter__(self) -> "HeleketClient":
        await self._ensure_session()
        return self

    async def __aexit__(
        self,
        exc_type: Optional[Type[BaseException]],
        exc_val: Optional[BaseException],
        exc_tb: Optional[TracebackType],
    ) -> None:
        await self.close_session()

    async def payment_service(self) -> PaymentService:
        """Getting payment service"""
        if self._payment_service is None:
            service = await self._create_service_with_payment_key(PaymentService)
            self._payment_service = service
        return self._payment_service

    async def payout_service(self) -> PayoutService:
        """Getting payout service"""
        if self._payout_service is None:
            service = await self._create_service_with_payout_key(PayoutService)
            self._payout_service = service
        return self._payout_service

    async def static_wallet_service(self) -> StaticWalletService:
        """Getting static wallet service"""
        if self._static_wallet_service is None:
            service = await self._create_service_with_payment_key(StaticWalletService)
            self._static_wallet_service = service
        return self._static_wallet_service

    async def finance_service(self) -> FinanceService:
        """Getting finance service"""
        if self._finance_service is None:
            service = await self._create_service_with_payment_key(FinanceService)
            self._finance_service = service
        return self._finance_service

    async def close_session(self) -> None:
        session = self._session
        if not self._session_is_valid(session):
            return
        await session.close()
        self._session = None
        self._static_wallet_service = None
        self._finance_service = None
        self._payment_service = None
        self._payout_service = None

    async def _create_service_with_payment_key(
        self, service: Type[PaymentKeyServices]
    ) -> PaymentKeyServices:
        if not self.__payment_api_key:
            raise ValueError("Payment API key is empty")
        return service(
            RequestBuilder(
                merchant_id=self.__merchant_id,
                api_key=self.__payment_api_key,
                session=await self._ensure_session(),
                config=self._config,
            )
        )

    async def _create_service_with_payout_key(
        self, service: Type[PayoutKeyServices]
    ) -> PayoutKeyServices:
        if not self.__payout_api_key:
            raise ValueError("Payout API key is empty")
        return service(
            RequestBuilder(
                merchant_id=self.__merchant_id,
                api_key=self.__payout_api_key,
                session=await self._ensure_session(),
                config=self._config,
            )
        )

    async def _ensure_session(self) -> ClientSession:
        session = self._session

        if self._session_is_valid(session):
            return session

        async with self._session_lock:
            session = self._session
            if not self._session_is_valid(session):
                timeout = ClientTimeout(total=self._config.timeout_s)
                connector = TCPConnector(
                    limit=self._config.connector_limit,
                    limit_per_host=self._config.connector_limit_per_host,
                    ttl_dns_cache=self._config.ttl_dns_cache,
                    enable_cleanup_closed=True,
                )
                session = ClientSession(
                    timeout=timeout,
                    connector=connector,
                )
                self._session = session

        return session

    @staticmethod
    def _session_is_valid(session: Optional[ClientSession]) -> TypeGuard[ClientSession]:
        return session is not None and not session.closed
