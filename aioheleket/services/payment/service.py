"""Payment endpoints: invoices, refunds, history and discounts."""

from datetime import datetime
from decimal import Decimal
from typing import Any, Dict, List, Optional, Union
from uuid import UUID

from aioheleket.request_builder import RequestBuilder
from aioheleket.typings.aliases import (
    CourseSourceStr,
    CryptoCurrencyStr,
    Currency,
    NetworkStr,
    ThemeStr,
)
from aioheleket.typings.schemas import QrCodeImage, Service

from ..base_service import BaseService
from .methods import (
    CreatePayment,
    CreatePaymentRefund,
    GenerateQrCode,
    GetAmlLinks,
    GetDiscountListInfo,
    GetPaymentHistory,
    GetPaymentInfo,
    GetServicesInfo,
    SetDiscount,
)
from .types import AmlLink, Discount, Payment, PaymentHistory


class PaymentService(BaseService):
    """
    Service for creating and managing invoices.

    Requires the payment API key. Refunds additionally require the payout API
    key, because the refund endpoint is authenticated as a payout operation.
    """

    def __init__(self, request_builder: RequestBuilder):
        super().__init__(request_builder=request_builder)

    # async def test_webhook(
    #     self,
    #     url_callback: str,
    #     currency: CryptoCurrencyStr,
    #     network: NetworkStr,
    #     status: PaymentStatusStr = PaymentStatus.PAID,
    #     uuid: Optional[str] = None,
    #     order_id: Optional[str] = None,
    # ) -> List[Any]:
    #     """Test webhooks for payments.

    #     Use this method to verify that you receive webhooks and can validate
    #     their signature.

    #     doc https://doc.heleket.hk/methods/payments/testing-webhook#testing_payment

    #     Args:
    #         url_callback: URL to which webhooks with payment status are sent.
    #         currency: Invoice cryptocurrency code.
    #         network: Invoice network code.
    #         status: Payment status.
    #         uuid: Invoice UUID.
    #         order_id: Invoice order ID.

    #     Returns:
    #         Empty list on successful processing.
    #     """
    #     return await self._create_test_webhook(
    #         "/test-webhook/payment",
    #         url_callback=url_callback,
    #         currency=currency,
    #         network=network,
    #         status=status,
    #         uuid=uuid,
    #         order_id=order_id,
    #     )
    #
    # async def resend_webhook(
    #     self,
    #     uuid: Union[str, None] = None,
    #     order_id: Union[str, None] = None,
    # ) -> List[Any]:
    #     """Resend the webhook for an invoice.

    #     Only finalized invoices can be resent: ``wrong_amount``, ``paid`` or
    #     ``paid_over``. The invoice must have ``url_callback`` set at creation.

    #     Provide either ``uuid`` or ``order_id``. If both are provided, ``order_id``
    #     takes precedence.

    #     doc https://doc.heleket.hk/methods/payments/resend-webhook

    #     Args:
    #         uuid: Invoice UUID.
    #         order_id: Invoice order ID.

    #     Returns:
    #         Empty list on successful processing.
    #     """
    #     if uuid is None and order_id is None:
    #         raise ValueError("Required parameter not passed: uuid or order_id")
    #
    #     request_data = {"uuid": uuid, "order_id": order_id}
    #     result = await self._get_list_result_data(
    #         "POST", "/payment/resend", request_data
    #     )
    #     return result

    async def create_invoice(
        self,
        amount: str,
        currency: Currency,
        order_id: str,
        lifetime: int = 3600,
        network: Optional[NetworkStr] = None,
        url_callback: Optional[str] = None,
        url_return: Optional[str] = None,
        url_success: Optional[str] = None,
        is_payment_multiple: bool = True,
        to_currency: Optional[CryptoCurrencyStr] = None,
        subtract: int = 0,
        accuracy_payment_percent: str = "0",
        additional_data: Optional[str] = None,
        currencies: Optional[List[Dict[str, str]]] = None,
        except_currencies: Optional[List[Dict[str, str]]] = None,
        course_source: Optional[CourseSourceStr] = None,
        from_referral_code: Optional[str] = None,
        discount_percent: Optional[int] = None,
        is_refresh: bool = False,
        payer_email: Optional[str] = None,
        theme: Optional[ThemeStr] = None,
    ) -> Payment:
        """
        Create an invoice.

        doc https://doc.heleket.hk/methods/payments/creating-invoice

        Args:
            amount: Amount to be paid. Use ``.`` as the decimal separator, for example ``10.28``.
            currency: Currency code.
            order_id: Order ID in your system. Only letters, digits, underscores and dashes are allowed.
            lifetime: Invoice lifetime in seconds. Must be between 300 and 43200. Defaults to 3600.
            network: Blockchain network code.
            url_callback: URL to which webhooks with payment status are sent.
            url_return: URL to return to before payment.
            url_success: URL to return to after successful payment.
            is_payment_multiple: Whether the user may pay the remaining amount in several transactions.
            to_currency: Target cryptocurrency for conversion. Must be a cryptocurrency code, not fiat.
            subtract: Percentage of the payment commission charged to the client.
            accuracy_payment_percent: Acceptable payment inaccuracy percentage.
            additional_data: Additional information for you, not shown to the client.
            currencies: Allowed currencies, for example ``[{"currency": "USDT", "network": "ETH"}]``.
            except_currencies: Excluded currencies, in the same format as ``currencies``.
            course_source: Exchange rate source. Defaults to Heleket rates.
            from_referral_code: Referral code of the merchant who makes the request.
            discount_percent: Positive values set a discount, negative values add a commission.
            is_refresh: Refresh an expired invoice. Only ``address``, ``payment_status`` and ``expired_at`` change.
            payer_email: Payer email.
            theme: Payment form UI theme.

        Returns:
            Payment object.
        """
        method = CreatePayment(
            amount=amount,
            currency=currency,
            order_id=order_id,
            lifetime=lifetime,
            network=network,
            url_callback=url_callback,
            url_return=url_return,
            url_success=url_success,
            is_payment_multiple=is_payment_multiple,
            to_currency=to_currency,
            subtract=subtract,
            accuracy_payment_percent=Decimal(accuracy_payment_percent),
            additional_data=additional_data,
            currencies=currencies,
            except_currencies=except_currencies,
            course_source=course_source,
            from_referral_code=from_referral_code,
            discount_percent=discount_percent,
            is_refresh=is_refresh,
            payer_email=payer_email,
            theme=theme,
        )
        return await self._request_builder.send_request(method)

    async def payment_info(
        self,
        *,
        uuid: Union[str, UUID, None] = None,
        order_id: Union[str, None] = None,
    ) -> Payment:
        """
        Get payment information.

        Provide either ``uuid`` or ``order_id``. If both are provided, ``order_id`` takes precedence.

        doc https://doc.heleket.hk/methods/payments/payment-information

        Args:
            uuid: Invoice UUID.
            order_id: Invoice order ID.

        Returns:
            Invoice details.
        """
        method = GetPaymentInfo(order_id=order_id, uuid=uuid)
        return await self._request_builder.send_request(method)

    async def get_aml_links(
        self,
        *,
        uuid: Union[str, UUID, None] = None,
        order_id: Union[str, None] = None,
    ) -> List[AmlLink]:
        """
        Get AML links.

        A payment can fall under AML verification and move to the locked status. To unlock the funds,
        the payer must complete an AML questionnaire — KYC or SoF (Source of Funds).

        Provide either ``uuid`` or ``order_id``. If both are provided, ``order_id`` takes precedence.

        doc https://doc.heleket.hk/methods/payments/aml-links

        Args:
            uuid: Invoice UUID.
            order_id: Invoice order ID.

        Returns:
            AML questionnaire links for the invoice.
        """
        method = GetAmlLinks(uuid=uuid, order_id=order_id)
        return await self._request_builder.send_request(method)

    async def generate_qr_code(self, payment_uuid: Union[str, UUID]) -> QrCodeImage:
        """
        Generate a QR code for an invoice.

        doc https://doc.heleket.hk/methods/payments/qr-code-pay-form

        Args:
            payment_uuid: Invoice UUID.

        Returns:
            Base64-encoded QR code image.
        """
        method = GenerateQrCode(merchant_payment_uuid=payment_uuid)
        return await self._request_builder.send_request(method)

    async def refund_payment(
        self,
        refund_address: str,
        is_subtract: bool,
        uuid: Union[str, UUID, None] = None,
        order_id: Union[str, None] = None,
        amount: Optional[str] = None,
    ) -> List[Any]:
        """
        Refund a payment.

        Provide either ``uuid`` or ``order_id``. If both are provided, ``uuid`` takes precedence.

        doc https://doc.heleket.hk/methods/payouts/refund

        The refund endpoint is authenticated with the payout API key, so the
        client must be configured with ``payout_api_key``.

        Args:
            refund_address: Address to which the refund is made.
            is_subtract: Where the commission is deducted from:
                ``True`` - merchant balance;
                ``False`` - refund amount.
            uuid: Invoice UUID.
            order_id: Invoice order ID.
            amount: Refund amount. Defaults to the full invoice amount.

        Returns:
            Empty list on successful processing.
        """
        method = CreatePaymentRefund(
            address=refund_address,
            is_subtract=is_subtract,
            uuid=uuid,
            order_id=order_id,
            amount=amount,
        )
        return await self._request_builder.send_request(method)

    async def payment_history(
        self,
        date_from: Optional[datetime] = None,
        date_to: Optional[datetime] = None,
        cursor: Optional[str] = None,
    ) -> PaymentHistory:
        """
        Get payment history.

        doc https://doc.heleket.hk/methods/payments/payment-history

        Args:
            date_from: Filter by creation date, from.
            date_to: Filter by creation date, to.
            cursor: Pagination cursor from a previous response.

        Returns:
            Invoice history page.
        """
        date_format = "%Y-%m-%d %H:%M:%S"
        date_from_str = date_from.strftime(date_format) if isinstance(date_from, datetime) else date_from
        date_to_str = date_to.strftime(date_format) if isinstance(date_to, datetime) else date_to

        method = GetPaymentHistory(date_from=date_from_str, date_to=date_to_str, cursor=cursor)
        return await self._request_builder.send_request(method)

    async def services_info(self) -> List[Service]:
        """
        Get available payment services.

        Payment services store settings used when creating an invoice: currencies,
        networks, limits and commissions.

        doc https://doc.heleket.hk/methods/payments/list-of-services

        Returns:
            Available payment services with limits and commissions.
        """
        method = GetServicesInfo()
        return await self._request_builder.send_request(method)

    async def discount_list(self) -> List[Discount]:
        """
        Retrieve configured payment discounts.

        doc https://doc.heleket.hk/other/discount-payment/list-of-discounts

        Returns:
            Discounts configured per currency and network.
        """
        method = GetDiscountListInfo()
        return await self._request_builder.send_request(method)

    async def set_discount(
        self,
        currency: CryptoCurrencyStr,
        network: NetworkStr,
        discount_percent: int,
    ) -> Discount:
        """
        Set a discount for a payment method.

        Positive values give buyers a discount. Negative values add a commission
        that can cover conversion costs or match a local exchange rate.

        doc https://doc.heleket.hk/other/discount-payment/set-discount-to-payment-method

        Args:
            currency: Currency code.
            network: Blockchain network code.
            discount_percent: Discount percentage. Positive values give buyers a
                discount, negative values add a commission.

        Returns:
            Applied discount configuration.
        """
        method = SetDiscount(network=network, currency=currency, discount_percent=discount_percent)
        return await self._request_builder.send_request(method)
