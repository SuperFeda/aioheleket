"""Static wallet endpoints: creation, blocking and refunds."""

from typing import Any, List, Optional, Union
from uuid import UUID

from aioheleket.enums import StaticWalletStatus
from aioheleket.request_builder import RequestBuilder
from aioheleket.typings.aliases import (
    CryptoCurrencyStr,
    NetworkStr,
    StaticWalletStatusStr,
)
from aioheleket.typings.schemas import QrCodeImage

from ..base_service import BaseService
from .methods import (
    BlockWallet,
    CreateWallet,
    GenerateQrCode,
    RefundOnBlockedAddress,
    TestWebhook,
)
from .types import (
    BlockWalletResult,
    RefundOnBlockedAddressResult,
    StaticWallet,
)


class StaticWalletService(BaseService):
    """
    Service for managing static wallets.

    Requires the payment API key.
    """

    def __init__(self, request_builder: RequestBuilder):
        super().__init__(request_builder=request_builder)

    async def test_webhook(
        self,
        url_callback: str,
        currency: CryptoCurrencyStr,
        network: NetworkStr,
        status: StaticWalletStatusStr = StaticWalletStatus.PAID,
        uuid: Optional[str] = None,
        order_id: Optional[str] = None,
    ) -> List[Any]:
        """
        Test webhooks for static wallets.

        Use this method to verify that you receive webhooks and can validate their signature.

        doc https://doc.heleket.hk/methods/payments/testing-webhook#testing_wallet

        Args:
            url_callback: URL to which webhooks with payment status are sent.
            currency: Invoice cryptocurrency code.
            network: Invoice network code.
            status: Static wallet status.
            uuid: Invoice UUID.
            order_id: Invoice order ID.

        Returns:
            Empty list on successful processing.
        """
        method = TestWebhook(
            url_callback=url_callback,
            currency=currency,
            network=network,
            status=status,
            uuid=uuid,
            order_id=order_id,
        )
        return await self._request_builder.send_request(method)

    async def create_wallet(
        self,
        currency: CryptoCurrencyStr,
        network: NetworkStr,
        order_id: str,
        url_callback: Optional[str] = None,
        from_referral_code: Optional[str] = None,
    ) -> StaticWallet:
        """
        Create a static wallet.

        A commission of 2 TRX is charged when creating a static wallet. This fee
        covers the cost of wallet creation and is applied only once, during the
        first transaction.

        doc https://doc.heleket.hk/methods/payments/creating-static

        Args:
            currency: Currency code.
            network: Blockchain network code.
            order_id: Order ID in your system. Only letters, digits, underscores and dashes are allowed.
            url_callback: URL to which the webhook is sent after each top-up of the wallet.
            from_referral_code: Referral code of the merchant who makes the request.

        Returns:
            Created static wallet.
        """
        method = CreateWallet(
            currency=currency,
            order_id=order_id,
            network=network,
            url_callback=url_callback,
            from_referral_code=from_referral_code,
        )
        return await self._request_builder.send_request(method)

    async def block_wallet(
        self,
        uuid: Union[str, UUID, None] = None,
        order_id: Union[str, None] = None,
        is_force_refund: bool = False,
    ) -> BlockWalletResult:
        """
        Block a static wallet.

        Further payments are not credited to the wallet balance. The funds can be
        refunded once to the addresses from which they came.

        Provide either ``uuid`` or ``order_id``. If both are provided, ``order_id`` takes precedence.

        doc https://doc.heleket.hk/methods/payments/block-wallet

        Args:
            uuid: UUID of the static wallet. Required unless ``order_id`` is provided.
            order_id: Order ID of the static wallet. Takes precedence when both identifiers are supplied.
            is_force_refund: Refund all incoming payments to the sender's address.

        Returns:
            UUID and status of the blocked wallet.
        """
        method = BlockWallet(is_force_refund=is_force_refund, uuid=uuid, order_id=order_id)
        return await self._request_builder.send_request(method)

    async def generate_qr_code(self, wallet_uuid: Union[str, UUID]) -> QrCodeImage:
        """
        Generate a QR code for a static wallet address.

        doc https://doc.heleket.hk/methods/payments/qr-code-pay-form

        Args:
            wallet_uuid: UUID of a static wallet.

        Returns:
            Base64-encoded QR code image.
        """
        method = GenerateQrCode(wallet_address_uuid=wallet_uuid)
        return await self._request_builder.send_request(method)

    async def blocked_address_refund(
        self,
        refund_address: str,
        uuid: Union[str, UUID, None] = None,
        order_id: Union[str, None] = None,
    ) -> RefundOnBlockedAddressResult:
        """
        Refund payments on a blocked address.

        A refund can be made only once.

        Provide either ``uuid`` or ``order_id``. If both are provided, ``uuid`` takes precedence.

        doc https://doc.heleket.hk/methods/payments/refundblocked

        Args:
            refund_address: Address that receives all blocked funds.
            uuid: UUID of the static wallet. Takes precedence when both identifiers are supplied.
            order_id: Order ID of the static wallet. Used when ``uuid`` is not provided.

        Returns:
            Refund commission and amount.
        """
        method = RefundOnBlockedAddress(address=refund_address, uuid=uuid, order_id=order_id)
        return await self._request_builder.send_request(method)
