from typing import Any, Dict, List, Literal, Union

from aioheleket.enums import (
    AMLLinkStatus,
    CourseSource,
    CryptoCurrency,
    FiatCurrency,
    Network,
    PaymentStatus,
    PayoutStatus,
    Priority,
    StaticWalletStatus,
)

__all__ = [
    "JsonResult",
    "JsonObject",
    "JsonList",
    "AMLLinkStatusStr",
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
]

JsonObject = Dict[str, Any]
JsonList = List[JsonObject]
JsonResult = Union[JsonObject, JsonList]
HttpMethod = Literal["POST", "GET"]
Currency = Union[FiatCurrency, CryptoCurrency, str]
CryptoCurrencyStr = Union[CryptoCurrency, str]
FiatCurrencyStr = Union[FiatCurrency, str]
NetworkStr = Union[Network, str]
PaymentStatusStr = Union[PaymentStatus, str]
PayoutStatusStr = Union[PayoutStatus, str]
StaticWalletStatusStr = Union[StaticWalletStatus, str]
CourseSourceStr = Union[CourseSource, str]
PriorityStr = Union[Priority, str]
AMLLinkStatusStr = Union[AMLLinkStatus, str]
