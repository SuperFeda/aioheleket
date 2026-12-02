from typing import Optional

from pydantic import UUID4, Field, HttpUrl

from aioheleket.typings.aliases import CryptoCurrencyStr, NetworkStr
from aioheleket.typings.base import HeleketMethodWithOrderIdOrUuid, PaymentHeleketMethod
from aioheleket.typings.fields import OrderID
from aioheleket.typings.schemas import QrCodeImage

from .types import BlockWalletResult, RefundOnBlockedAddressResult, StaticWallet


class CreateWallet(PaymentHeleketMethod[StaticWallet]):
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
    __api_method__ = "/wallet/block-address"
    __http_method__ = "POST"
    __returning__ = BlockWalletResult

    is_force_refund: bool = False


class GenerateQrCode(PaymentHeleketMethod[QrCodeImage]):
    __api_method__ = "/wallet/qr"
    __http_method__ = "POST"
    __returning__ = QrCodeImage

    wallet_address_uuid: UUID4


class RefundOnBlockedAddress(
    PaymentHeleketMethod[RefundOnBlockedAddressResult],
    HeleketMethodWithOrderIdOrUuid,
):
    __api_method__ = "/wallet/blocked-address-refund"
    __http_method__ = "POST"
    __returning__ = RefundOnBlockedAddressResult

    address: str = Field(pattern=r"^[a-zA-Z0-9_-]+$")
