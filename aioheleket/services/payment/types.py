"""Response models for the payment service."""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import List, Optional

from pydantic import AliasChoices, Field

from aioheleket.typings.aliases import CryptoCurrencyStr, NetworkStr
from aioheleket.typings.base import AioheleketObject
from aioheleket.typings.schemas import Pagination


class Payment(AioheleketObject):
    """
    Represents an invoice/payment object.

    Contains all information about a payment invoice, including amounts,
    currencies, payment details, status and timestamps.

    Note:
        - Timestamps are returned in ISO 8601 format and may include a UTC offset.
        - The ``txid`` field may be absent in certain P2P payment scenarios.

    Attributes:
        uuid: Unique identifier of the invoice.
        order_id: Order identifier in the merchant's system.
        amount: Invoice amount.
        status: Payment status.
        commission: Heleket commission amount.
        payment_amount: Amount actually paid by the customer.
        payment_amount_usd: Amount actually paid by the customer in USD.
        discount_percent: Percentage of discount or additional fee passed in request parameters.
        discount: Actual discount or additional fee amount in cryptocurrency.
            Example: If invoice amount is 15 USD and discount_percent is -5,
            discount value will be -0.75. Formula: amount + discount = payer_amount.
        payer_amount: Amount in ``payer_currency`` that the customer must pay, including discount or additional fee.
        payer_currency: Currency in which the customer must make payment. If null, customer can choose specific currency on payment page.
        payer_amount_exchange_rate: Exchange rate used for ``payer_amount``.
        currency: Invoice currency code.
        merchant_amount: Amount in cryptocurrency that will be credited to merchant's balance.
            If ``payer_currency`` parameter is not specified in invoice, value will be null.
        network: Blockchain network code.
        address: Wallet address for payment.
        from_: Wallet address from which payment was made.
        txid: Transaction hash in blockchain.
            This field won't exist if:
            1) Payment was made via P2P (customer withdrew from their Heleket account to the invoice address)
            2) Payment hasn't been made
            3) Payment had issues or customer made an error and it was marked as "paid" manually
        payment_status: Payment status (string representation).
        url: URL of the payment page.
        expired_at: Invoice expiration timestamp.
        is_final: Whether the invoice is finalized. When invoice is finalized, it cannot be paid (either paid or expired).
        additional_data: Additional information.
        created_at: Invoice creation date.
        updated_at: Last invoice update date.
        comments: Comments or notes.
        address_qr_code: QR code with wallet address for payment.
        convert: Information about automatic currency conversion. Present only when automatic conversion
            is enabled for the ``payer_currency``. If not enabled, this field will be None.
    """

    uuid: str
    order_id: str
    amount: Decimal
    status: str
    commission: Optional[Decimal] = None
    payment_amount: Optional[Decimal] = None
    payment_amount_usd: Optional[Decimal] = None
    discount_percent: Optional[int] = None
    discount: Decimal
    payer_amount: Decimal
    payer_currency: Optional[str] = None
    payer_amount_exchange_rate: Optional[str] = None
    currency: str
    merchant_amount: Optional[Decimal] = None
    network: Optional[str] = None
    address: Optional[str] = None
    from_: Optional[str] = Field(None, alias="from")
    txid: Optional[str] = None
    payment_status: str
    url: str
    expired_at: int
    is_final: bool
    additional_data: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    comments: Optional[str] = None
    address_qr_code: Optional[str] = None
    convert: Optional[PaymentConvert] = None


class PaymentConvert(AioheleketObject):
    """
    Information about automatic currency conversion for a payment.

    This structure is present when automatic conversion is enabled for the ``payer_currency``
    (e.g., automatic conversion from BTC to USDT).

    Attributes:
        to_currency: The currency code that the payment will be converted to.
        commission: Conversion commission amount.
        rate: Conversion rate applied.
        amount: Converted amount in `to_currency` that was added to the merchant's balance,
            after deducting all commissions. This amount equals `merchant_amount * rate`.
    """

    to_currency: str
    commission: Decimal
    rate: str
    amount: Decimal


class ShortCurrencyInfo(AioheleketObject):
    """
    Currency/network pair used in invoice currency filters.

    Attributes:
        currency: Currency code.
        network: Blockchain network code. When omitted, all networks of the currency are allowed.
    """

    currency: CryptoCurrencyStr
    network: Optional[NetworkStr] = None


class AmlLink(AioheleketObject):
    """
    AML questionnaire link information.

    Attributes:
        link: URL of the AML questionnaire to be provided to the payer.
        expired_at: Date and time when the link expires in UTC.
        status: Current status of the AML questionnaire.
    """

    link: str
    expired_at: datetime
    status: str


class PaymentDataInHistory(AioheleketObject):
    """
    Invoice entry returned by the payment history endpoint.

    Attributes:
        uuid: Unique identifier of the invoice.
        order_id: Order identifier in the merchant's system.
        amount: Invoice amount.
        payment_amount_usd: Amount actually paid in USD.
        payment_amount: Amount actually paid by the customer.
        payer_amount: Amount the customer must pay in ``payer_currency``.
        payer_amount_exchange_rate: Exchange rate used for ``payer_amount``.
        discount_percent: Percentage of discount or additional fee.
        discount: Discount or additional fee amount in cryptocurrency.
        payer_currency: Currency in which the customer paid.
        currency: Invoice currency code.
        comments: Comments or notes.
        merchant_amount: Amount credited to the merchant's balance.
        network: Blockchain network code.
        address: Wallet address for payment.
        from_: Wallet address from which the payment was made.
        txid: Transaction hash in the blockchain.
        additional_data: Additional merchant information.
        commission: Heleket commission amount.
        address_qr_code: QR code with the wallet address.
        payment_status: Payment status.
        status: Invoice status.
        url: URL of the payment page.
        expired_at: Invoice expiration timestamp.
        is_final: Whether the invoice is finalized.
        created_at: Invoice creation date.
        updated_at: Last invoice update date.
    """

    uuid: str
    order_id: str
    amount: Decimal
    payment_amount_usd: Optional[Decimal] = None
    payment_amount: Optional[Decimal] = None
    payer_amount: Decimal
    payer_amount_exchange_rate: Optional[Decimal] = None
    discount_percent: Optional[Decimal] = None
    discount: Decimal
    payer_currency: str
    currency: str
    comments: Optional[str] = None
    merchant_amount: Optional[Decimal] = None
    network: Optional[str] = None
    address: Optional[str] = None
    from_: Optional[str] = Field(None, alias="from")
    txid: Optional[str] = None
    additional_data: Optional[str] = None
    commission: Optional[Decimal] = None
    address_qr_code: Optional[str] = None
    payment_status: str
    status: str
    url: str
    expired_at: int
    is_final: bool
    created_at: datetime
    updated_at: datetime


class PaymentHistory(AioheleketObject):
    """
    Payment history page.

    Attributes:
        items: List of operations.
        paginate: Pagination object containing information about the number of
            elements on the current page and cursors to the previous and next pages.
    """

    items: List[PaymentDataInHistory] = Field(default_factory=list)
    paginate: Pagination


class Discount(AioheleketObject):
    """
    Represents a discount configuration for a specific cryptocurrency and network.

    This class contains info of the discount percentage applicable to transactions
    using a particular cryptocurrency on a specific blockchain network.

    Attributes:
        currency: Currency code to which the discount applies.
        network: Blockchain network code to which the discount applies.
        discount: Discount percentage applied to transactions.
    """

    currency: CryptoCurrencyStr
    network: NetworkStr
    discount: int = Field(0, validation_alias=AliasChoices("discount", "discount_percent"))
