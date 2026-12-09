"""
High-level client for the Heleket API.

The client owns a single HTTP session (unless a custom session is supplied),
builds a request builder lazily and exposes one service per Heleket entity.
"""

from types import TracebackType
from typing import Mapping, Optional, Type, TypeVar, Union

from aioheleket.request_builder import RequestBuilder
from aioheleket.services import (
    FinanceService,
    PaymentService,
    PayoutService,
    StaticWalletService,
)
from aioheleket.session import AiohttpSession, SessionConfig
from aioheleket.typings.base import API_URL, BaseSession
from aioheleket.webhooks.verifier import WebhookVerifier

PaymentKeyServices = TypeVar("PaymentKeyServices", PaymentService, FinanceService, StaticWalletService)
PayoutKeyServices = TypeVar("PayoutKeyServices", bound=PayoutService)


class HeleketClient:
    """
    Client for interacting with the Heleket API.

    The client provides access to specialized services, each handling a specific Heleket entity: payments, payouts,
    static wallets and finance (balances and exchange rates).

    Each service requires its own API key:

    - ``payment_service()``, ``static_wallet_service()`` and ``finance_service()`` use ``payment_api_key``;
    - ``payout_service()`` uses ``payout_api_key``.

    The HTTP session is created lazily the first time a service is requested.
    Close it with ``close_session`` or use the client as an async context manager.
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
        """
        Initialize the client.

        Args:
            merchant_id: Merchant UUID. Required and must not be empty.
            payment_api_key: API key used by payment, static wallet and finance services.
            payout_api_key: API key used by the payout service.
            session: Custom session implementation. When provided, the client does not create or close an HTTP
                session, and ``session_config``/``api_url`` are ignored.
            session_config: Configuration for the default ``AiohttpSession``.
            api_url: Base API URL. Defaults to ``https://api.heleket.hk/v1``.

        Raises:
            ValueError: If ``merchant_id`` is empty.
        """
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
        """Enter the async context manager and create the HTTP session."""
        self._get_session()
        return self

    async def __aexit__(
        self,
        exc_type: Optional[Type[BaseException]],
        exc_val: Optional[BaseException],
        exc_tb: Optional[TracebackType],
    ) -> None:
        """Leave the async context manager and close the owned HTTP session."""
        await self.close_session()

    def webhook_verifier(self, webhook_keys: Optional[Mapping[str, str]] = None) -> WebhookVerifier:
        """Create a verifier for incoming Heleket webhook requests."""
        return WebhookVerifier(payment_api_key=self.__payment_api_key, webhook_keys=webhook_keys)

    def payment_service(self) -> PaymentService:
        """Return the payment service.

        Raises:
            ValueError: If ``payment_api_key`` was not provided.
        """
        if not self.__payment_api_key:
            raise ValueError("To get payment service, you need an payment API key.")
        if self._payment_service is None:
            self._payment_service = PaymentService(self._get_request_builder())
        return self._payment_service

    def finance_service(self) -> FinanceService:
        """Return the finance service.

        Raises:
            ValueError: If ``payment_api_key`` was not provided.
        """
        if not self.__payment_api_key:
            raise ValueError("To get finance service, you need an payment API key.")
        if self._finance_service is None:
            self._finance_service = FinanceService(self._get_request_builder())
        return self._finance_service

    def static_wallet_service(self) -> StaticWalletService:
        """Return the static wallet service.

        Raises:
            ValueError: If ``payment_api_key`` was not provided.
        """
        if not self.__payment_api_key:
            raise ValueError("To get static wallet service, you need an payment API key.")
        if self._static_wallet_service is None:
            self._static_wallet_service = StaticWalletService(self._get_request_builder())
        return self._static_wallet_service

    def payout_service(self) -> PayoutService:
        """Return the payout service.

        Raises:
            ValueError: If ``payout_api_key`` was not provided.
        """
        if not self.__payout_api_key:
            raise ValueError("To get payout service, you need an payout API key.")
        if self._payout_service is None:
            self._payout_service = PayoutService(self._get_request_builder())
        return self._payout_service

    def _get_request_builder(self) -> RequestBuilder:
        """Return the shared request builder, creating it on first use."""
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
        """Return the HTTP session, creating the default one on first use."""
        if self._session is None:
            self._session = AiohttpSession(config=self._config, api_url=self._api_url)
        return self._session

    async def close_session(self) -> None:
        """Close the HTTP session owned by the client."""
        if self._session is not None and self._owns_session is True:
            await self._session.close()
            self._session = None
            self._static_wallet_service = None
            self._finance_service = None
            self._payment_service = None
            self._payout_service = None
            self._request_builder = None
