from typing import Optional

from pydantic import UUID4, Field

from aioheleket.types.base import (
    PaymentHeleketMethod,
    HeleketMethodWithOrderId32OrUuid,
)
from aioheleket.types.aliases import (
    CryptoCurrencyStr,
    NetworkStr,
)
from aioheleket.validation.fields import HttpUrl255, OrderID100
from aioheleket.validation.schemas import QrCodeImage
from .types import StaticWallet, BlockWalletResult, RefundOnBlockedAddressResult


class CreateWallet(PaymentHeleketMethod[StaticWallet]):
    __api_method__ = "/wallet"
    __http_method__ = "POST"
    __returning__ = StaticWallet

    currency: CryptoCurrencyStr
    network: NetworkStr
    order_id: OrderID100
    url_callback: Optional[HttpUrl255] = None
    from_referral_code: Optional[str] = None


class BlockWallet(
    PaymentHeleketMethod[BlockWalletResult],
    HeleketMethodWithOrderId32OrUuid,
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
    HeleketMethodWithOrderId32OrUuid,
):
    __api_method__ = "/wallet/blocked-address-refund"
    __http_method__ = "POST"
    __returning__ = RefundOnBlockedAddressResult

    address: str = Field(min_length=10, max_length=128, pattern=r"^[a-zA-Z0-9_-]+$")
