"""
Type aliases used across the SDK.

The ``*Str`` aliases accept either an enum member or its plain string value,
so callers can use whichever form is convenient.
"""

from typing import Any, Dict, List, Literal, Union

from aioheleket.enums import (
    AmlLinkStatus,
    CourseSource,
    CryptoCurrency,
    FiatCurrency,
    Network,
    PaymentStatus,
    PayoutStatus,
    Priority,
    StaticWalletStatus,
    Theme,
)

__all__ = [
    "JsonResult",
    "JsonObject",
    "JsonList",
    "AmlLinkStatusStr",
    "HttpMethod",
    "Currency",
    "FiatCurrencyStr",
    "NetworkStr",
    "PriorityStr",
    "PayoutStatusStr",
    "PaymentStatusStr",
    "StaticWalletStatusStr",
    "CourseSourceStr",
    "CryptoCurrencyStr",
    "HeleketKeyType",
    "ThemeStr",
]

#: A decoded JSON object.
JsonObject = Dict[str, Any]
#: A decoded JSON array of objects.
JsonList = List[JsonObject]
#: A decoded JSON value that is either an object or an array of objects.
JsonResult = Union[JsonObject, JsonList]
#: HTTP methods supported by the API.
HttpMethod = Literal["POST", "GET"]
#: Kind of API key required by a method.
HeleketKeyType = Literal["payment", "payout"]
#: Currency code: fiat enum, crypto enum, or a plain string.
Currency = Union[FiatCurrency, CryptoCurrency, str]
#: Cryptocurrency code or its plain string value.
CryptoCurrencyStr = Union[CryptoCurrency, str]
#: Fiat currency code or its plain string value.
FiatCurrencyStr = Union[FiatCurrency, str]
#: Blockchain network code or its plain string value.
NetworkStr = Union[Network, str]
#: Payment status or its plain string value.
PaymentStatusStr = Union[PaymentStatus, str]
#: Payout status or its plain string value.
PayoutStatusStr = Union[PayoutStatus, str]
#: Static wallet status or its plain string value.
StaticWalletStatusStr = Union[StaticWalletStatus, str]
#: Exchange rate source or its plain string value.
CourseSourceStr = Union[CourseSource, str]
#: Payout priority or its plain string value.
PriorityStr = Union[Priority, str]
#: AML link status or its plain string value.
AmlLinkStatusStr = Union[AmlLinkStatus, str]
#: Payment form theme or its plain string value.
ThemeStr = Union[Theme, str]
