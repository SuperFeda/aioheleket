"""Response models for the finance service."""

from decimal import Decimal
from typing import List, Optional

from pydantic import Field

from aioheleket.typings.base import AioheleketObject


class CurrencyBalance(AioheleketObject):
    """
    Balance of a single currency.

    Attributes:
        currency_code: Cryptocurrency code.
        crypto_balance: Amount in cryptocurrency.
        usd_balance: Amount in USD.
        uuid: Wallet UUID.
    """

    currency_code: str
    crypto_balance: Decimal = Field(alias="balance")
    usd_balance: Optional[Decimal] = Field(None, alias="balance_usd")
    uuid: str


class Balance(AioheleketObject):
    """
    The class contains balance information for the merchant and the user.

    Attributes:
        merchant: Balance on the merchant.
        user: Balance on the user.
    """

    merchant: List[CurrencyBalance]
    user: List[CurrencyBalance]


class BalanceResult(AioheleketObject):
    """
    Wrapper returned by the balance endpoint.

    Attributes:
        balance: Merchant and user balances.
    """

    balance: Balance


class Course(AioheleketObject):
    """
    Represents an exchange rate between two currencies.

    This class defines the conversion rate for exchanging one cryptocurrency
    to another currency (which could be a cryptocurrency or fiat currency).

    Attributes:
        from_: The source currency code from which the exchange is made.
        to: The target currency code to which the exchange is made.
        course: The exchange rate for converting from the source to target currency.
    """

    from_: str = Field(alias="from")
    to: str
    course: Decimal
