"""
Pydantic models for incoming Heleket webhook events.
"""

from decimal import Decimal
from typing import Annotated, Literal, Optional, Union

from pydantic import Field

from aioheleket.typings.base import AioheleketObject


class WebhookConvert(AioheleketObject):
    """Automatic currency-conversion details in a payment webhook."""

    to_currency: str
    rate: str
    amount: Decimal
    commission: Optional[Decimal] = None


class PaymentWebhook(AioheleketObject):
    """Notification about an invoice/payment status change."""

    type: Literal["payment"]
    uuid: str
    order_id: str
    amount: Decimal
    payment_amount: Optional[Decimal] = None
    payment_amount_usd: Optional[Decimal] = None
    merchant_amount: Optional[Decimal] = None
    commission: Optional[Decimal] = None
    is_final: bool
    status: str
    from_: Optional[str] = Field(default=None, alias="from")
    wallet_address_uuid: Optional[str] = None
    network: Optional[str] = None
    currency: Optional[str] = None
    payer_currency: Optional[str] = None
    additional_data: Optional[str] = None
    convert: Optional[WebhookConvert] = None
    txid: Optional[str] = None
    sign: str

    def is_successful(self) -> bool:
        """Return whether Heleket reports a successful payment."""
        return self.status in ("paid", "paid_over")


class WalletWebhook(AioheleketObject):
    """Notification about a payment received by a static wallet."""

    type: Literal["wallet"]
    uuid: str
    order_id: str
    amount: Decimal
    payment_amount: Optional[Decimal] = None
    payment_amount_usd: Optional[Decimal] = None
    merchant_amount: Optional[Decimal] = None
    commission: Optional[Decimal] = None
    is_final: bool
    status: str
    from_: Optional[str] = Field(default=None, alias="from")
    wallet_address_uuid: Optional[str] = None
    network: Optional[str] = None
    currency: Optional[str] = None
    payer_currency: Optional[str] = None
    additional_data: Optional[str] = None
    convert: Optional[WebhookConvert] = None
    txid: Optional[str] = None
    sign: str

    def is_successful(self) -> bool:
        """Return whether Heleket reports a successful payment."""
        return self.status in ("paid", "paid_over")


class PayoutWebhook(AioheleketObject):
    """Notification about a payout status change."""

    type: Literal["payout"]
    uuid: str
    order_id: str
    amount: Decimal
    merchant_amount: Optional[Decimal] = None
    commission: Optional[Decimal] = None
    is_final: bool
    status: str
    txid: Optional[str] = None
    currency: Optional[str] = None
    network: Optional[str] = None
    payer_currency: Optional[str] = None
    payer_amount: Optional[Decimal] = None
    sign: str

    def is_successful(self) -> bool:
        """Return whether Heleket reports a successful payout."""
        return self.status == "paid"


WebhookEvent = Annotated[
    Union[
        PaymentWebhook,
        WalletWebhook,
        PayoutWebhook,
    ],
    Field(discriminator="type"),
]


__all__ = [
    "WebhookConvert",
    "PaymentWebhook",
    "WalletWebhook",
    "PayoutWebhook",
    "WebhookEvent",
]
