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

JsonObject = Dict[str, Any]
JsonList = List[JsonObject]
JsonResult = Union[JsonObject, JsonList]
HttpMethod = Literal["POST", "GET"]
HeleketKeyType = Literal["payment", "payout"]
Currency = Union[FiatCurrency, CryptoCurrency, str]
CryptoCurrencyStr = Union[CryptoCurrency, str]
FiatCurrencyStr = Union[FiatCurrency, str]
NetworkStr = Union[Network, str]
PaymentStatusStr = Union[PaymentStatus, str]
PayoutStatusStr = Union[PayoutStatus, str]
StaticWalletStatusStr = Union[StaticWalletStatus, str]
CourseSourceStr = Union[CourseSource, str]
PriorityStr = Union[Priority, str]
AmlLinkStatusStr = Union[AmlLinkStatus, str]
ThemeStr = Union[Theme, str]
