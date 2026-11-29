from decimal import Decimal
from typing import List, Optional

from pydantic import Field

from aioheleket.typings.base import AioheleketObject


class CurrencyBalance(AioheleketObject):
    """
    The class that stores information about the amount of any currency in a balance.

    Attributes:
        currency_code (str): code of cryptocurrency
        crypto_balance (Decimal): amount in cryptocurrency
        usd_balance (Decimal): amount in USD
        uuid (str): Wallet UUID
    """

    currency_code: str
    crypto_balance: Decimal = Field(alias="balance")
    usd_balance: Optional[Decimal] = Field(None, alias="balance_usd")
    uuid: str


class Balance(AioheleketObject):
    """
    The class contains balance information for the merchant and the user.

    Attributes:
        merchant (List[CurrencyBalance]): Balance on the merchant.
        user (List[CurrencyBalance]): Balance on the user.
    """

    merchant: List[CurrencyBalance]
    user: List[CurrencyBalance]


class BalanceResult(AioheleketObject):
    balance: Balance


class Course(AioheleketObject):
    """
    Represents an exchange rate between two currencies.

    This class defines the conversion rate for exchanging one cryptocurrency
    to another currency (which could be a cryptocurrency or fiat currency).

    Attributes:
        from_ (str): The source currency code from which the exchange is made.
        to (str): The target currency code to which the exchange is made.
        course (Decimal): The exchange rate for converting from the source to target currency.
    """

    from_: str = Field(alias="from")
    to: str
    course: Decimal
