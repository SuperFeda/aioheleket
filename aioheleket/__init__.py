"""
Asynchronous Python SDK for the Heleket cryptocurrency payment API.

The package exposes the high-level ``HeleketClient`` and the enums used by the API models.
Create a client, obtain a service and call its methods:

from aioheleket import HeleketClient

client = HeleketClient(
    merchant_id="<merchant_id>",
    payment_api_key="<payment_api_key>"
)
payment = await client.payment_service().create_invoice(
    amount="2",
    currency="USDT",
    order_id="order_1"
)

All returned objects are immutable Pydantic models. Close the HTTP session with ``await client.close_session()`` or
use the client as an async context manager.
"""

from .__meta__ import __version__
from .client import HeleketClient
from .enums import (
    AmlLinkStatus,
    CourseSource,
    CryptoCurrency,
    FiatCurrency,
    Lifetime,
    Network,
    PaymentStatus,
    PayoutStatus,
    Priority,
    StaticWalletStatus,
    Theme,
)
from .session.aiohttp_session import AiohttpSession
from .session.session_config import SessionConfig
from .webhooks import WebhookVerifier

__all__ = [
    "HeleketClient",
    "SessionConfig",
    "AiohttpSession",
    "WebhookVerifier",
    "CryptoCurrency",
    "FiatCurrency",
    "Network",
    "CourseSource",
    "PaymentStatus",
    "AmlLinkStatus",
    "PayoutStatus",
    "StaticWalletStatus",
    "Priority",
    "Lifetime",
    "Theme",
    "__version__",
]
