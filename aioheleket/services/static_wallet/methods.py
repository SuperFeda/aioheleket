"""API methods for the static wallet service."""

from typing import Any, List, Optional

from pydantic import UUID4, Field, HttpUrl

from aioheleket.enums import StaticWalletStatus
from aioheleket.typings.aliases import CryptoCurrencyStr, NetworkStr, StaticWalletStatusStr
from aioheleket.typings.base import HeleketMethodWithOrderIdOrUuid, PaymentHeleketMethod
from aioheleket.typings.fields import OrderID
from aioheleket.typings.schemas import QrCodeImage

from .types import BlockWalletResult, RefundOnBlockedAddressResult, StaticWallet


class CreateWallet(PaymentHeleketMethod[StaticWallet]):
    """
    Create a static wallet.

    ``POST /wallet``
    """

    __api_method__ = "/wallet"
    __http_method__ = "POST"
    __returning__ = StaticWallet

    currency: CryptoCurrencyStr
    network: NetworkStr
    order_id: OrderID
    url_callback: Optional[HttpUrl] = None
    from_referral_code: Optional[str] = None


class BlockWallet(
    PaymentHeleketMethod[BlockWalletResult],
    HeleketMethodWithOrderIdOrUuid,
):
    """
    Block a static wallet.

    ``POST /wallet/block-address``
    """

    __api_method__ = "/wallet/block-address"
    __http_method__ = "POST"
    __returning__ = BlockWalletResult

    is_force_refund: bool = False


class GenerateQrCode(PaymentHeleketMethod[QrCodeImage]):
    """
    Generate a QR code for a static wallet address.

    ``POST /wallet/qr``
    """

    __api_method__ = "/wallet/qr"
    __http_method__ = "POST"
    __returning__ = QrCodeImage

    wallet_address_uuid: UUID4


class RefundOnBlockedAddress(
    PaymentHeleketMethod[RefundOnBlockedAddressResult],
    HeleketMethodWithOrderIdOrUuid,
):
    """
    Refund payments received on a blocked static wallet.

    ``POST /wallet/blocked-address-refund``
    """

    __api_method__ = "/wallet/blocked-address-refund"
    __http_method__ = "POST"
    __returning__ = RefundOnBlockedAddressResult

    address: str = Field(pattern=r"^[a-zA-Z0-9_-]+$")


class TestWebhook(
    PaymentHeleketMethod[List[Any]],
    HeleketMethodWithOrderIdOrUuid,
):
    __api_method__ = "/test-webhook/wallet"
    __http_method__ = "POST"
    __returning__ = List[Any]

    url_callback: HttpUrl
    currency: CryptoCurrencyStr
    network: NetworkStr
    status: StaticWalletStatusStr = Field(default=StaticWalletStatus.PAID, validate_default=True)
