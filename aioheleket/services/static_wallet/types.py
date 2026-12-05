"""Response models for the static wallet service."""

from __future__ import annotations

from decimal import Decimal

from aioheleket.typings.base import AioheleketObject


class StaticWallet(AioheleketObject):
    """
    Represents a merchant's wallet for a specific blockchain network.

    Attributes:
        wallet_uuid: Unique identifier of the merchant's master wallet.
        uuid: Unique identifier of the wallet in the specific network.
        address: Blockchain wallet address for the specified network.
        order_id: Order identifier in the merchant's system (for order tracking).
        network: Network code identifying the blockchain network.
        currency: Currency code of the wallet's network.
        url: URL of the payment form associated with this wallet.
    """

    wallet_uuid: str
    uuid: str
    address: str
    order_id: str
    network: str
    currency: str
    url: str


class BlockWalletResult(AioheleketObject):
    """
    Result of blocking a static wallet.

    Attributes:
        uuid: UUID of the static wallet.
        status: Wallet status after blocking (for example ``blocked``).
    """

    uuid: str
    status: str


class RefundOnBlockedAddressResult(AioheleketObject):
    """
    Result of refunding a blocked static wallet.

    Attributes:
        commission: Refund commission amount.
        amount: Amount refunded to the address.
    """

    commission: Decimal
    amount: Decimal
