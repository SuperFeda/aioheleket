from typing import Optional, Union
from uuid import UUID

from aioheleket.request_builder import RequestBuilder
from aioheleket.types.aliases import (
    CryptoCurrencyStr,
    NetworkStr,
)
from aioheleket.validation.schemas import QrCodeImage

from .types import (
    StaticWallet,
    RefundOnBlockedAddressResult,
    BlockWalletResult,
)
from .methods import (
    RefundOnBlockedAddress,
    CreateWallet,
    GenerateQrCode,
    BlockWallet,
)
from ..base_service import BaseService


class StaticWalletService(BaseService):
    """
    Service for managing static wallets
    """

    def __init__(self, request_builder: RequestBuilder):
        super().__init__(request_builder=request_builder)

    # async def test_webhook(
    #     self,
    #     url_callback: str,
    #     currency: CryptoCurrencyStr,
    #     network: NetworkStr,
    #     status: StaticWalletStatusStr = StaticWalletStatus.PAID,
    #     uuid: Optional[str] = None,
    #     order_id: Optional[str] = None,
    # ) -> List[Any]:
    #     """
    #     To ensure that you are correctly receiving webhooks and can validate the signature,
    #     you should use this method to test webhooks for payment.
    #
    #     doc https://doc.heleket.com/methods/payments/testing-webhook#testing_wallet
    #
    #     :param url_callback: URL to which webhooks with payment status will be sent (*)
    #     :param currency: Invoice crypro currency code (*)
    #     :param network: Invoice network code (*)
    #     :param status: Static wallet status (*)
    #     :param uuid: UUID of the invoice
    #     :param order_id: Order ID of the invoice
    #
    #     :return: Empty list on successful processing
    #     """
    #     return await self._create_test_webhook(
    #         "/test-webhook/wallet",
    #         url_callback=url_callback,
    #         currency=currency,
    #         network=network,
    #         status=status,
    #         uuid=uuid,
    #         order_id=order_id,
    #     )

    async def create_wallet(
        self,
        currency: CryptoCurrencyStr,
        network: NetworkStr,
        order_id: str,
        url_callback: Optional[str] = None,
        from_referral_code: Optional[str] = None,
    ) -> StaticWallet:
        """
        Creating a Static wallet

        (! A commission of 2 TRX is charged when creating a static wallet. This fee covers the cost of wallet
        creation and is applied only once, during the first transaction.)

        doc https://doc.heleket.com/methods/payments/creating-static

        Args:
            currency (Union[CryptoCurrency, str]): Currency code (*)
            network (Union[Network, str]): Blockchain network code (*)
            order_id (str): Order ID in your system. The parameter should be a string consisting of alphabetic characters,
                numbers, underscores, and dashes. It should not contain any spaces or special characters. (*)
            url_callback (Optional[str]): URL, to which the webhook will be sent after each top-up of the wallet
            from_referral_code (Optional[str]): The merchant who makes the request connects to a referrer by code.
                For example, you are an application that generates invoices via the Heleket API and your customers
                are other stores. They enter their api key and merchant id in your application, and you send
                requests with their credentials and passing your referral code. Thus,
                your clients become referrals on your Heleket account and you will receive income from their turnover.

        Returns:
            Wallet object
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
        Block static wallet.

        When you need to block your clients static wallet, all the further payments will not be credited to
        his balance. You can make a refund of this funds only once. The funds will be returned to
        the addresses from which they came.

        (You must provide either ``uuid`` or ``order_id``. If both are provided, identification is performed by ``order_id``.)

        doc https://doc.heleket.com/methods/payments/block-wallet

        Args:
            uuid (Union[str, UUID, None]): uuid of a static wallet
            order_id (Union[str, None]): Order ID of a static wallet
            is_force_refund (bool): Refund all incoming payments to sender’s address

        Returns:
            A tuple where the first element is the wallet UUID and the second is its status.
        """
        method = BlockWallet(
            is_force_refund=is_force_refund, uuid=uuid, order_id=order_id
        )
        return await self._request_builder.send_request(method)

    async def generate_qr_code(self, wallet_uuid: Union[str, UUID]) -> QrCodeImage:
        """
        Generate a QR-code for the static wallet address

        doc https://doc.heleket.com/methods/payments/qr-code-pay-form

        Args:
            wallet_uuid (str): uuid of a static wallet

        Returns:
            Base64 encode QR-code image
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
        Refund payments on blocked address.

        You can make a refund only once.

        (You must provide either ``uuid`` or ``order_id``. If both are provided, identification is performed by ``uuid``.)

        doc https://doc.heleket.com/methods/payments/refundblocked

        :param refund_address: Refund all blocked funds to this address (*)
        :param uuid: uuid of a static wallet (*)
        :param order_id: Order ID of a static wallet (*)

        :return: A tuple where the first element is the refund commission and the second is its amount of refund.
        """
        method = RefundOnBlockedAddress(
            address=refund_address, uuid=uuid, order_id=order_id
        )
        return await self._request_builder.send_request(method)
