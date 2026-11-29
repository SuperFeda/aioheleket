from __future__ import annotations

from pydantic import Field, AliasChoices
from decimal import Decimal
from typing import Optional, List
from datetime import datetime

from aioheleket.types.aliases import CryptoCurrencyStr, NetworkStr, AmlLinkStatusStr
from aioheleket.types.base import AioheleketObject
from aioheleket.validation.schemas import Pagination


class Payment(AioheleketObject):
    """
    Represents an invoice/payment object in the payment system.

    Contains all information about a payment invoice including amounts, currencies,
    payment details, status, and timestamps.

    Notes:
        - All timestamps use UTC+3 timezone.
        - The ``txid`` field may be absent in certain P2P payment scenarios.

    Attributes:
        uuid (str): Unique identifier of the invoice.
        order_id (str): Order identifier in the merchant's system.
        amount (Decimal): Invoice amount.
        status (str): Payment status.
        commission (str): Heleket commission amount.
        payment_amount (Optional[Decimal]): Amount actually paid by the customer.
        payment_amount_usd (Optional[Decimal]): Amount actually paid by the customer in USD.
        discount_percent (Decimal): Percentage of discount or additional fee passed in request parameters.
        discount (Decimal): Actual discount or additional fee amount in cryptocurrency.
            Example: If invoice amount is 15 USD and discount_percent is -5,
            discount value will be -0.75. Formula: amount + discount = payer_amount.
        payer_amount (Decimal): Amount in ``payer_currency`` that the customer must pay,
            including discount or additional fee.
        payer_currency (Optional[str]): Currency in which the customer must make payment.
            If null, customer can choose specific currency on payment page.
        currency (str): Invoice currency code.
        merchant_amount (Optional[Decimal]): Amount in cryptocurrency that will be credited to merchant's balance.
            If ``payer_currency`` parameter is not specified in invoice, value will be null.
        network (str): Blockchain network code.
        address (str): Wallet address for payment.
        from_ (Optional[str]): Wallet address from which payment was made.
        txid (Optional[str]): Transaction hash in blockchain.
            This field won't exist if:
            1) Payment was made via P2P (customer withdrew from their Heleket account to the invoice address)
            2) Payment hasn't been made
            3) Payment had issues or customer made an error and it was marked as "paid" manually
        payment_status (str): Payment status (string representation).
        url (str): URL of the payment page.
        expired_at (int): Invoice expiration timestamp.
        is_final (bool): Whether the invoice is finalized.
            When invoice is finalized, it cannot be paid (either paid or expired).
        additional_data (Optional[str]): Additional information.
        created_at (datetime): Invoice creation date (UTC+3 timezone).
        updated_at (datetime): Last invoice update date (UTC+3 timezone).
        comments (Optional[str]): Comments or notes.
        address_qr_code (str): QR code with wallet address for payment.
        convert (Optional[PaymentConvert]): Information about automatic currency conversion.
            Present only when automatic conversion is enabled for the payer_currency.
            If not enabled, this field will be None.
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
        to_currency (str): The currency code that the payment will be converted to.
        commission (Decimal): Conversion commission amount.
        rate (str): Conversion rate applied.
        amount (Decimal): Converted amount in `to_currency` that was added to the merchant's balance,
            after deducting all commissions. This amount equals `merchant_amount * rate`.
    """

    to_currency: str
    commission: Decimal
    rate: str
    amount: Decimal


class ShortCurrencyInfo(AioheleketObject):
    currency: CryptoCurrencyStr
    network: Optional[NetworkStr] = None


class AmlLink(AioheleketObject):
    """
    AML questionnaire link information.

    Attributes:
        link (str): URL of the AML questionnaire to be provided to the payer.
        expired_at (datetime): Date and time when the link expires in UTC.
        status (AMLLinkStatusStr): Current status of the AML questionnaire.
    """

    link: str
    expired_at: datetime
    status: AmlLinkStatusStr


class PaymentDataInHistory(AioheleketObject):
    uuid: str
    order_id: str
    amount: Decimal
    payment_amount_usd: Decimal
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
    Attributes:
        items (List[PaymentDataInHistory]): List of operations.
        paginate (Pagination): Pagination object containing information about the number of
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
        currency (CryptoCurrencyStr): Currency code to which the discount applies.
        network (NetworkStr): Blockchain network code to which the discount applies.
        discount (int): Discount percentage applied to transactions.
    """

    currency: CryptoCurrencyStr
    network: NetworkStr
    discount: int = Field(
        0, ge=-99, le=100, validation_alias=AliasChoices("discount", "discount_percent")
    )
