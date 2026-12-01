from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, ClassVar, Final, FrozenSet, Generic, Optional, TypeVar, Union

from pydantic import UUID4, BaseModel, ConfigDict, model_validator

from aioheleket.typings.fields import OrderID32, OrderID100, OrderID128

from .aliases import HeleketKeyType, HttpMethod

HeleketResponse = TypeVar("HeleketResponse")

API_URL: Final[str] = "https://api.heleket.hk/v1"


class BaseSession(ABC):
    @abstractmethod
    async def send_request(
        self,
        merchant_id: str,
        payout_key: Union[None, str],
        payment_key: Union[None, str],
        method: HeleketMethod[HeleketResponse],
    ) -> HeleketResponse: ...

    @abstractmethod
    async def close(self) -> None: ...


class AioheleketObject(BaseModel):
    model_config = ConfigDict(
        extra="allow",
        frozen=True,
        use_enum_values=True,
    )


class HeleketMethod(AioheleketObject, Generic[HeleketResponse]):
    """
    Base class for all Heleket API methods (command pattern).

    Attributes:
        __api_method__: URL path (may contain ``{field_name}`` placeholders).
        __http_method__: ``"GET"`` or ``"POST"``.
        __returning__: response model class.
        __api_key_type__: ``"payment"`` or ``"payout"``.
    """

    __api_method__: ClassVar[str]
    __http_method__: ClassVar[HttpMethod]
    __returning__: ClassVar[Any]
    __api_key_type__: ClassVar[HeleketKeyType]
    __query_fields__: ClassVar[FrozenSet[str]] = frozenset()
    __path_fields__: ClassVar[FrozenSet[str]] = frozenset()


class PaymentHeleketMethod(HeleketMethod[HeleketResponse], Generic[HeleketResponse]):
    __api_key_type__ = "payment"


class PayoutHeleketMethod(HeleketMethod[HeleketResponse], Generic[HeleketResponse]):
    __api_key_type__ = "payout"


class HeleketMethodWithOrderId100OrUuid:
    order_id: Optional[OrderID100] = None
    uuid: Optional[UUID4] = None

    @model_validator(mode="after")
    def validate_ids(self) -> "HeleketMethodWithOrderId100OrUuid":
        if not self.order_id and not self.uuid:
            raise ValueError("Required parameter not passed: uuid or order_id")
        return self


class HeleketMethodWithOrderId128OrUuid:
    order_id: Optional[OrderID128] = None
    uuid: Optional[UUID4] = None

    @model_validator(mode="after")
    def validate_ids(self) -> "HeleketMethodWithOrderId128OrUuid":
        if not self.order_id and not self.uuid:
            raise ValueError("Required parameter not passed: uuid or order_id")
        return self


class HeleketMethodWithOrderId32OrUuid:
    order_id: Optional[OrderID32] = None
    uuid: Optional[UUID4] = None

    @model_validator(mode="after")
    def validate_ids(self) -> "HeleketMethodWithOrderId32OrUuid":
        if not self.order_id and not self.uuid:
            raise ValueError("Required parameter not passed: uuid or order_id")
        return self
