"""
Base classes shared by the SDK.

This module defines the session protocol, the Pydantic base model used by all
API objects, and the command objects that describe individual API methods.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, ClassVar, Final, FrozenSet, Generic, Optional, TypeVar, Union

from pydantic import UUID4, BaseModel, ConfigDict, model_validator

from aioheleket.typings.fields import OrderID

from .aliases import HeleketKeyType, HttpMethod

HeleketResponse = TypeVar("HeleketResponse")

API_URL: Final[str] = "https://api.heleket.hk/v1"


class BaseSession(ABC):
    """Protocol implemented by HTTP transports used by the client."""

    @abstractmethod
    async def send_request(
        self,
        merchant_id: str,
        payout_key: Union[None, str],
        payment_key: Union[None, str],
        method: HeleketMethod[HeleketResponse],
    ) -> HeleketResponse:
        """
        Execute an API method.

        Args:
            merchant_id: Merchant UUID.
            payout_key: API key for payout methods.
            payment_key: API key for payment methods.
            method: Method to execute.

        Returns:
            Parsed response of the method's ``__returning__`` type.
        """
        ...

    @abstractmethod
    async def close(self) -> None:
        """Release any resources held by the session."""
        ...


class AioheleketObject(BaseModel):
    """
    Base Pydantic model for Heleket requests and responses.

    Models are immutable, accept unknown fields (the API may add new ones),
    and store enum values as plain strings.
    """

    model_config = ConfigDict(
        extra="allow",
        frozen=True,
        use_enum_values=True,
    )


class HeleketMethod(AioheleketObject, Generic[HeleketResponse]):
    """Base class for all Heleket API methods (command pattern).

    Attributes:
        __api_method__: URL path (may contain ``{field_name}`` placeholders).
        __http_method__: ``"GET"`` or ``"POST"``.
        __returning__: Response model class.
        __api_key_type__: ``"payment"`` or ``"payout"``.
        __query_fields__: Fields sent as URL query parameters.
        __path_fields__: Fields substituted into the URL path.
    """

    __api_method__: ClassVar[str]
    __http_method__: ClassVar[HttpMethod]
    __returning__: ClassVar[Any]
    __api_key_type__: ClassVar[HeleketKeyType]
    __query_fields__: ClassVar[FrozenSet[str]] = frozenset()
    __path_fields__: ClassVar[FrozenSet[str]] = frozenset()


class PaymentHeleketMethod(HeleketMethod[HeleketResponse], Generic[HeleketResponse]):
    """Method authenticated with the payment API key."""

    __api_key_type__ = "payment"


class PayoutHeleketMethod(HeleketMethod[HeleketResponse], Generic[HeleketResponse]):
    """Method authenticated with the payout API key."""

    __api_key_type__ = "payout"


class HeleketMethodWithOrderIdOrUuid:
    """
    Mixin for methods that accept either ``order_id`` or ``uuid``.

    At least one of the two identifiers must be provided.
    """

    order_id: Optional[OrderID] = None
    uuid: Optional[UUID4] = None

    @model_validator(mode="after")
    def validate_ids(self) -> "HeleketMethodWithOrderIdOrUuid":
        """
        Ensure that at least one identifier is present.

        Returns:
            The validated method.

        Raises:
            ValueError: If neither ``order_id`` nor ``uuid`` is set.
        """
        if not self.order_id and not self.uuid:
            raise ValueError("Required parameter not passed: uuid or order_id")
        return self
