"""Payout endpoints: withdrawals, transfers, history and services."""

from datetime import datetime
from typing import List, Optional, Union
from uuid import UUID

from aioheleket.enums import Priority
from aioheleket.request_builder import RequestBuilder
from aioheleket.typings.aliases import (
    CourseSourceStr,
    CryptoCurrencyStr,
    Currency,
    NetworkStr,
    PriorityStr,
)
from aioheleket.typings.schemas import Service

from ..base_service import BaseService
from .methods import (
    CreatePayout,
    CreatePayoutWithdrawalAmount,
    GetPayoutHistory,
    GetPayoutInfo,
    GetServicesInfo,
    TransferToBusiness,
    TransferToPersonal,
)
from .types import (
    Payout,
    PayoutHistory,
    PayoutWithdrawalAmount,
    Transfer,
)


class PayoutService(BaseService):
    """
    Service for creating and managing payouts.

    Requires the payout API key.
    """

    def __init__(self, request_builder: RequestBuilder):
        super().__init__(request_builder=request_builder)

    # async def test_webhook(
    #     self,
    #     url_callback: str,
    #     currency: CryptoCurrencyStr,
    #     network: NetworkStr,
    #     status: PayoutStatusStr = PayoutStatus.PAID,
    #     uuid: Optional[str] = None,
    #     order_id: Optional[str] = None,
    # ) -> List[Any]:
    #     """Test webhooks for payouts.

    #     Use this method to verify that you receive webhooks and can validate
    #     their signature.

    #     doc https://doc.heleket.hk/methods/payments/testing-webhook#testing_payout

    #     Args:
    #         url_callback: URL to which webhooks with payment status are sent.
    #         currency: Invoice cryptocurrency code.
    #         network: Invoice network code.
    #         status: Payout status.
    #         uuid: Invoice UUID.
    #         order_id: Invoice order ID.

    #     Returns:
    #         Empty list on successful processing.
    #     """
    #     return await self._create_test_webhook(
    #         "/test-webhook/payout",
    #         url_callback=url_callback,
    #         currency=currency,
    #         network=network,
    #         status=status,
    #         uuid=uuid,
    #         order_id=order_id,
    #     )

    async def create_invoice(
        self,
        amount: str,
        currency: Currency,
        order_id: str,
        address: str,
        is_subtract: bool,
        network: Optional[NetworkStr] = None,
        url_callback: Optional[str] = None,
        to_currency: Optional[CryptoCurrencyStr] = None,
        course_source: Optional[CourseSourceStr] = None,
        from_currency: Optional[str] = None,
        priority: PriorityStr = Priority.RECOMMENDED,
        memo: Optional[str] = None,
    ) -> Payout:
        """
        Create a payout.

        doc https://doc.heleket.hk/methods/payouts/creating-payout

        Args:
            amount: Payout amount.
            currency: Currency code for the payout. If the currency is fiat, ``to_currency`` is required.
            order_id: Order ID in your system. Only letters, digits, underscores and dashes are allowed.
            address: Wallet address to which the withdrawal is made.
            is_subtract: Where the withdrawal fee is deducted from:
                ``True`` - from your balance;
                ``False`` - from the payout amount.
            network: Blockchain network code. Not required when the currency has only one network.
            url_callback: URL to which webhooks with payout status are sent.
            to_currency: Cryptocurrency code in which the payout is made. Used when ``currency`` is fiat.
            course_source: Exchange rate source. Applied only when ``currency`` is fiat.
            from_currency: Currency to convert from. Only USDT is supported.
            priority: Withdrawal priority. Applied only for BTC, ETH, POLYGON and BSC.
            memo: Additional identifier for TON.

        Returns:
            Created payout.
        """
        method = CreatePayout(
            amount=amount,
            currency=currency,
            order_id=order_id,
            address=address,
            is_subtract=is_subtract,
            network=network,
            url_callback=url_callback,
            to_currency=to_currency,
            from_currency=from_currency,
            course_source=course_source,
            priority=priority,
            memo=memo,
        )
        return await self._request_builder.send_request(method)

    async def calc(
        self,
        amount: str,
        address: str,
        currency: Currency,
        is_subtract: bool,
        network: Optional[NetworkStr] = None,
        to_currency: Optional[str] = None,
        course_source: Optional[CourseSourceStr] = None,
        priority: PriorityStr = Priority.RECOMMENDED,
    ) -> PayoutWithdrawalAmount:
        """
        Calculate a payout amount.

        doc https://doc.heleket.hk/methods/payouts/calculate-sum-output

        Args:
            amount: Payout amount.
            currency: Currency code for the payout. If the currency is fiat, ``to_currency`` is required.
            address: Wallet address to which the withdrawal is made.
            is_subtract: Where the withdrawal fee is deducted from:
                ``True`` - from your balance;
                ``False`` - from the payout amount.
            network: Blockchain network code. Not required when the currency has only one network.
            to_currency: Cryptocurrency code in which the payout is made. Used when ``currency`` is fiat.
            course_source: Exchange rate source. Applied only when ``currency`` is fiat.
            priority: Withdrawal priority. Applied only for BTC, ETH, POLYGON and BSC.

        Returns:
            Calculated commission and payout amounts.
        """
        method = CreatePayoutWithdrawalAmount(
            amount=amount,
            currency=currency,
            address=address,
            is_subtract=is_subtract,
            network=network,
            to_currency=to_currency,
            course_source=course_source,
            priority=priority,
        )
        return await self._request_builder.send_request(method)

    async def transfer_to_personal_wallet(self, amount: str, currency: CryptoCurrencyStr) -> Transfer:
        """
        Transfer funds to the personal wallet.

        doc https://doc.heleket.hk/methods/payouts/transfer-to-personal

        Args:
            amount: Amount to transfer.
            currency: Currency code. Only a cryptocurrency code is allowed.

        Returns:
            Transaction identifiers and resulting balances.
        """
        method = TransferToPersonal(amount=amount, currency=currency)
        return await self._request_builder.send_request(method)

    async def transfer_to_business_wallet(self, amount: str, currency: CryptoCurrencyStr) -> Transfer:
        """
        Transfer funds to the business wallet.

        doc https://doc.heleket.hk/methods/payouts/transfer-to-business

        Args:
            amount: Amount to transfer.
            currency: Currency code. Only a cryptocurrency code is allowed.

        Returns:
            Transaction identifiers and resulting balances.
        """
        method = TransferToBusiness(amount=amount, currency=currency)
        return await self._request_builder.send_request(method)

    async def payout_info(
        self,
        *,
        uuid: Union[str, UUID, None] = None,
        order_id: Union[str, None] = None,
    ) -> Payout:
        """
        Get payout information.

        Provide either ``uuid`` or ``order_id``. If both are provided, ``order_id`` takes precedence.

        doc https://doc.heleket.hk/methods/payouts/payout-information

        Args:
            uuid: Payout UUID.
            order_id: Payout order ID.

        Returns:
            Payout details.
        """
        method = GetPayoutInfo(uuid=uuid, order_id=order_id)
        return await self._request_builder.send_request(method)

    async def payout_history(
        self,
        date_from: Optional[datetime] = None,
        date_to: Optional[datetime] = None,
        cursor: Optional[str] = None,
    ) -> PayoutHistory:
        """
        Get payout history.

        doc https://doc.heleket.hk/methods/payouts/payout-history

        Args:
            date_from: Filter by creation date, from.
            date_to: Filter by creation date, to.
            cursor: Pagination cursor from a previous response.

        Returns:
            Payout history page.
        """
        date_format = "%Y-%m-%d %H:%M:%S"
        date_from_str = date_from.strftime(date_format) if isinstance(date_from, datetime) else date_from
        date_to_str = date_to.strftime(date_format) if isinstance(date_to, datetime) else date_to

        method = GetPayoutHistory(date_from=date_from_str, date_to=date_to_str, cursor=cursor)
        return await self._request_builder.send_request(method)

    async def services_info(self) -> List[Service]:
        """
        Get available payout services.

        Payout services store settings used when creating a payout: currencies, networks, limits and commissions.

        doc https://doc.heleket.hk/methods/payouts/list-of-services

        Returns:
            Available payout services with limits and commissions.
        """
        method = GetServicesInfo()
        return await self._request_builder.send_request(method)
