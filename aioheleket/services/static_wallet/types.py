from __future__ import annotations

from decimal import Decimal

from aioheleket.types.base import AioheleketObject


class StaticWallet(AioheleketObject):
    """
    Represents a merchant's wallet for a specific blockchain network.

    This class contains information about a wallet address used for receiving payments
    in a particular cryptocurrency and network. It includes both the merchant's
    master wallet identifier and the specific network wallet details.

    Attributes:
        wallet_uuid (str): Unique identifier of the merchant's master wallet.
        uuid (str): Unique identifier of the wallet in the specific network.
        address (str): Blockchain wallet address for the specified network.
        order_id (str): Order identifier in the merchant's system (for order tracking).
        network (str): Network code identifying the blockchain network.
            Can be either a Network enum value or a string if the network is not predefined.
        currency (str): Currency code of the wallet's network.
            Can be either a CryptoCurrency enum value or a string for custom currencies.
        url (str): URL of the payment form associated with this wallet.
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

    """

    uuid: str
    status: str


class RefundOnBlockedAddressResult(AioheleketObject):
    """

    """

    commission: Decimal
    amount: Decimal
