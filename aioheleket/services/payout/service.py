from datetime import datetime
from typing import List, Optional, Union
from uuid import UUID

from aioheleket.enums import Priority
from aioheleket.request_builder import RequestBuilder
from aioheleket.types.aliases import (
    CourseSourceStr,
    CryptoCurrencyStr,
    Currency,
    NetworkStr,
    PriorityStr,
)
from aioheleket.validation.schemas import Service

from .types import (
    Payout,
    PayoutHistory,
    Transfer,
    PayoutWithdrawalAmount,
)
from .methods import (
    CreatePayout,
    CreatePayoutWithdrawalAmount,
    GetPayoutHistory,
    TransferToBusiness,
    TransferToPersonal,
    GetPayoutInfo,
    GetServicesInfo,
)
from ..base_service import BaseService


class PayoutService(BaseService):
    """
    Service for managing payouts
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
    #     """
    #     To ensure that you are correctly receiving webhooks and can validate the signature,
    #     you should use this method to test webhooks for payout.
    #
    #     doc https://doc.heleket.com/methods/payments/testing-webhook#testing_payout
    #
    #     :param url_callback: URL to which webhooks with payment status will be sent (*)
    #     :param currency: Invoice crypro currency code (*)
    #     :param network: Invoice network code (*)
    #     :param status: payout status (*)
    #     :param uuid: UUID of the invoice
    #     :param order_id: Order ID of the invoice
    #
    #     :return: Empty list on successful processing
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
        Creating a payout.

        The payouts through API are made only from your business wallets balances.

        Payouts can be made in different ways:

        1) You can choose to receive the payout in a specific cryptocurrency and the payout will then be
        automatically processed in that specific cryptocurrency. To do so, ensure that
        you have sufficient balance in that particular currency to cover all associated fees.

        2) Alternatively, you have the option to specify the payout amount in a fiat currency. In this case,
        the amount will be automatically converted to a specific cryptocurrency from your available balance. For instance,
        if you request a payout of 20 USD in LTC, the equivalent value will be deducted from your LTC balance.
        It is important to have enough funds in the corresponding cryptocurrency to cover all applicable fees.

        3) Another possibility is to specify the payout amount in a fiat currency, which will be automatically converted
        to a specific cryptocurrency using your USDT balance. This option is particularly useful when you have
        autoconvert enabled, as funds from your invoices are automatically converted to USDT. For example,
        if you want to make a payout of 20 USD in LTC but only have a balance in USDT, make sure you have
        sufficient USDT funds to cover all fees.

        4) Additionally, you can choose to specify the payout amount in any cryptocurrency of your preference.
        The payout will then be automatically processed in that specific cryptocurrency,
        utilizing your available USDT balance. It is crucial to have enough USDT balance to cover all associated fees.

        doc https://doc.heleket.com/methods/payouts/creating-payout

        Args:
            amount (str): Payout amount
            currency (Currency): Currency code for the payout. If Currency if fiat, the to_currency parameter is required.
            network (Union[Network, str]): Blockchain network code. Not required when the currency/to_currency is a cryptocurrency
                and has only one network, for example BTC
            order_id (str): Order ID in your system. The parameter should be a string consisting of alphabetic characters,
                numbers, underscores, and dashes. It should not contain any spaces or special characters.
            address: The address of the wallet to which the withdrawal will be made
            is_subtract (bool): Defines where the withdrawal fee will be deducted:
                ``True`` - from your balance;
                ``False`` - from payout amount, the payout amount will be decreased
            url_callback (Optional[str]): URL to which webhooks with payout status will be sent
            course_source (Optional[CourseSource]): The service from which the exchange rates are taken for
                conversion in the invoice. The parameter is applied only if the currency is fiat,
                otherwise the default value is taken from the merchant's settings.
            priority (Optional[Priority]): The parameter for selecting the withdrawal priority.
                The cost of the withdrawal fee  depends on the selected parameter.
                This parameter is applied only in case of using the BTC, ETH, POLYGON, and BSC networks.
            to_currency (Optional[CryptoCurrency]): Cryptocurrency code in which the payout will be made.
                It is used when the currency parameter is fiat.
            from_currency (Optional[str]): Allows to automatically convert the withdrawal amount and
                use the from_currency balance. Only USDT is available.
            memo (Optional[str]): Additional identifier for TON, used to specify a particular recipient or target

        Returns:
            Payout object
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
        Calculation of the withdrawal amount.

        doc https://doc.heleket.com/methods/payouts/calculate-sum-output

        Args:
            amount (str): Payout amount. (*)
            currency (Currency): Currency code for the payout. If Currency if fiat, the to_currency parameter is required. (*)
            address (str): The address of the wallet to which the withdrawal will be made. (*)
            is_subtract (bool): Defines where the withdrawal fee will be deducted:
                ``True`` - from your balance;
                ``False`` - from payout amount, the payout amount will be decreased; (*)
            network (Optional[Union[Network, str]]): Blockchain network code.
                Not required when the currency/to_currency is a cryptocurrency and has only one network,
                for example BTC.
            to_currency (Optional[str]): Cryptocurrency code in which the payout will be made.
                It is used when the currency parameter is fiat.
            course_source (Optional[Union[CourseSource, str]]): The service from which the exchange rates are taken for conversion in the invoice.
                The parameter is applied only if the currency is fiat,
                otherwise the default value is taken from the merchant's settings.
            priority (Optional[Union[Priority, str]]): The parameter for selecting the withdrawal priority. The cost of the withdrawal fee depends
                on the selected parameter. This parameter is applied only in case of using
                the BTC, ETH, POLYGON, and BSC networks.

        Returns:
            PayoutWithdrawalAmount object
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

    async def transfer_to_personal_wallet(
        self, amount: str, currency: CryptoCurrencyStr
    ) -> Transfer:
        """
        Transfer to personal wallet.

        doc https://doc.heleket.com/methods/payouts/transfer-to-personal

        :param amount: Amount to transfer
        :param currency: Currency code. **Only cryptocurrency code is allowed**.

        :return: Transfer object
        """
        method = TransferToPersonal(amount=amount, currency=currency)
        return await self._request_builder.send_request(method)

    async def transfer_to_business_wallet(
        self, amount: str, currency: CryptoCurrencyStr
    ) -> Transfer:
        """
        Transfer to business wallet.

        doc https://doc.heleket.com/methods/payouts/transfer-to-business

        :param amount: Amount to transfer
        :param currency: Currency code. **Only cryptocurrency code is allowed**.

        :return: Transfer object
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
        Get a payout info.

        (To get the payout information you need to pass one of the parameters, if you pass both, the payout will be identified by ``order_id``)

        doc https://doc.heleket.com/methods/payouts/payout-information

        :param uuid: Invoice uuid
        :param order_id: Invoice order ID

        :return: payout object
        """
        method = GetPayoutInfo(uuid=uuid, order_id=order_id)
        return await self._request_builder.send_request(method)

    async def payout_history(
        self, date_from: Optional[datetime] = None, date_to: Optional[datetime] = None
    ) -> PayoutHistory:
        """
        Getting a payout history.

        doc https://doc.heleket.com/methods/payouts/payout-history

        :param date_from: Filtering by creation date, from.
        :param date_to: Filtering by creation date, to.

        :return: History object
        """
        date_format = "%Y-%m-%d %H:%M:%S"
        date_from_str = (
            date_from.strftime(date_format)
            if isinstance(date_from, datetime)
            else date_from
        )
        date_to_str = (
            date_to.strftime(date_format) if isinstance(date_to, datetime) else date_to
        )

        method = GetPayoutHistory(date_from=date_from_str, date_to=date_to_str)
        return await self._request_builder.send_request(method)

    async def services_info(self) -> List[Service]:
        """
        Returns a list of available payout services.
        Payout services store settings that are taken into account when creating a payout.
        For example. currencies, networks, minimum and maximum limits, commissions.

        doc https://doc.heleket.com/methods/payouts/list-of-services
        """
        method = GetServicesInfo()
        return await self._request_builder.send_request(method)
