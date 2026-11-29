from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import List, Optional

from pydantic import Field

from aioheleket.typings.base import AioheleketObject
from aioheleket.validation.schemas import Pagination


class Payout(AioheleketObject):
    """
    Represents a payout transaction in the payment system.

    This class contains all information about a payout including amounts, currencies,
    transaction details, status, and conversion information if applicable.

    Attributes:
        uuid (str): Unique identifier of the payout.
        amount (Decimal): The payout amount in ``currency``.
        currency (str): The currency code for the payout.
        commission (Optional[Decimal]): The service commission amount.
        merchant_amount (Optional[Decimal]): The amount deducted from the merchant's balance, including all commissions.
        network (Network): The blockchain network code in which the payment is made.
        address (str): The wallet address to which the payment is made.
        txid (Optional[str]): The transaction identifier in the blockchain.
        status (str): The status of the payout (see all available statuses).
        is_final (bool): Whether the payout is finalized.
            The payout process is considered finalized once it has been successfully paid
            or if it has failed. In case of a failed payout, the funds will be returned
            to the merchant's balance, requiring a restart of the payout process.
        balance (Decimal): The remaining funds on the merchant's balance.
        payer_currency (str): The cryptocurrency code in which the payout is actually made.
            The payout currency will be sent to the payout address.
        payer_amount (Decimal): The payout amount in the payer's currency.
        convert (Optional[PayoutConvert]): Conversion information.
            Conversion is performed from ``from_currency`` to ``to_currency``.
            This field will not exist (None) if ``from_currency`` was not provided,
            or if it matches ``to_currency``.
    """

    uuid: str
    amount: Decimal
    currency: str
    commission: Optional[Decimal] = None
    merchant_amount: Optional[Decimal] = None
    network: str
    address: str
    txid: Optional[str] = None
    status: str
    is_final: bool
    balance: Decimal
    payer_currency: str
    payer_amount: Decimal
    convert: Optional[PayoutConvert] = None


class PayoutConvert(AioheleketObject):
    """
    Represents conversion information for a payout.

    This structure contains details about the currency conversion that occurs during a payout.
    It is only present when the payout involves converting from one currency to another.

    Attributes:
        to_currency (str): The target currency code to which the payment is converted.
        from_currency (str): The source currency code from which the payment is converted.
        from_amount (Decimal): The amount in ``from_currency`` that was deducted from the balance, after deducting all commissions.
        commission (Decimal): The conversion commission amount.
        rate (str): The conversion rate applied.
    """

    to_currency: str
    from_currency: str
    from_amount: Decimal
    commission: Decimal
    rate: str


class PayoutWithdrawalAmount(AioheleketObject):
    """
    Attributes:
        commission (Decimal): Heleket commission amount
        merchant_amount (Decimal): The amount to be removed from the merchant's balance
        payout_amount (Decimal): The amount that was sent to the address.
    """

    commission: Decimal
    merchant_amount: Decimal
    payout_amount: Decimal


class PayoutDataInHistory(AioheleketObject):
    uuid: str
    amount: Decimal
    currency: str
    network: str
    address: str
    txid: Optional[str] = None
    status: str
    payment_status: Optional[str] = None
    order_id: Optional[str] = None
    is_final: bool
    balance: Decimal
    created_at: datetime
    updated_at: datetime


class PayoutHistory(AioheleketObject):
    """
    Attributes:
        merchant_uuid (str): UUID of merchant.
        items (List[PayoutDataInHistory]): List of operations.
        paginate (Pagination): Pagination object containing information about the number of
            elements on the current page and cursors to the previous and next pages.
    """

    merchant_uuid: str
    items: List[PayoutDataInHistory] = Field(default_factory=list)
    paginate: Pagination


class Transfer(AioheleketObject):
    """
    Represents a transfer transaction between a personal wallet and a business wallet.

    This class contains information about a transfer operation, including transaction identifiers
    and resulting balances for both personal and business wallets.

    Attributes:
        user_wallet_transaction_uuid (str): Unique identifier of the transaction in the personal wallet.
        user_wallet_balance (Decimal): Balance of the personal wallet after the transfer.
        merchant_transaction_uuid (str): Unique identifier of the transaction in the business wallet.
        merchant_balance (Decimal): Balance of the business wallet after the transfer.
    """

    user_wallet_transaction_uuid: str
    user_wallet_balance: Decimal
    merchant_transaction_uuid: str
    merchant_balance: Decimal
