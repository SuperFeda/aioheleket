"""Enumerations used by the Heleket API."""

from enum import Enum, IntEnum


class StrEnum(str, Enum):
    """Base class for string enums whose members serialize to their value."""

    pass


class CryptoCurrency(StrEnum):
    """
    Cryptocurrency codes supported by Heleket.

    doc https://doc.heleket.hk/other/reference
    """

    VERSE = "VERSE"
    HMSTR = "HMSTR"
    GRAM = "GRAM"
    CGPT = "CGPT"
    AVAX = "AVAX"
    DASH = "DASH"
    DOGE = "DOGE"
    SHIB = "SHIB"
    USDC = "USDC"
    USDT = "USDT"
    BCH = "BCH"
    BNB = "BNB"
    BTC = "BTC"
    DAI = "DAI"
    ETH = "ETH"
    LTC = "LTC"
    POL = "POL"
    SOL = "SOL"
    TON = "TON"
    TRX = "TRX"
    XMR = "XMR"


class FiatCurrency(StrEnum):
    """Codes of some fiat currencies supported by Heleket."""

    RUB = "RUB"
    BYN = "BYN"
    UAH = "UAH"
    KZT = "KZT"
    UZS = "UZS"
    AZN = "AZN"
    KGS = "KGS"
    TJS = "TJS"
    TMT = "TMT"
    AMD = "AMD"
    USD = "USD"
    EUR = "EUR"
    GBP = "GBP"
    JPY = "JPY"
    CHF = "CHF"
    CAD = "CAD"
    CNY = "CNY"
    HKD = "HKD"
    KRW = "KRW"
    SEK = "SEK"
    NOK = "NOK"
    DKK = "DKK"
    PLN = "PLN"
    CZK = "CZK"
    TRY = "TRY"
    INR = "INR"
    BRL = "BRL"
    MXN = "MXN"
    ZAR = "ZAR"
    MYR = "MYR"
    IDR = "IDR"
    PHP = "PHP"
    VND = "VND"


class Network(StrEnum):
    """
    Blockchain network codes.

    doc https://doc.heleket.hk/other/reference
    """

    AVALANCHE = "AVALANCHE"
    ARBITRUM = "ARBITRUM"
    POLYGON = "POLYGON"
    TRON = "TRON"
    DASH = "DASH"
    DOGE = "DOGE"
    ETH = "ETH"
    BCH = "BCH"
    BSC = "BSC"
    BTC = "BTC"
    LTC = "LTC"
    SOL = "SOL"
    TON = "TON"
    XMR = "XMR"


class CourseSource(StrEnum):
    """
    Services from which exchange rates for invoice recalculation are taken.

    doc https://doc.heleket.hk/methods/payments/creating-invoice
    """

    EXMO = "Exmo"
    KUCOIN = "Kucoin"
    BINANCE = "Binance"
    BINANCEP2P = "BinanceP2P"


class PaymentStatus(StrEnum):
    """
    Payment statuses.

    doc https://doc.heleket.hk/methods/payments/payment-statuses
    """

    PROCESS = "process"
    CHECK = "check"
    PAID = "paid"
    PAID_OVER = "paid_over"
    FAIL = "fail"
    WRONG_AMOUNT = "wrong_amount"
    CANCEL = "cancel"
    SYSTEM_FAIL = "system_fail"
    REFUND_PROCESS = "refund_process"
    REFUND_FAIL = "refund_fail"
    REFUND_PAID = "refund_paid"
    LOCKED = "locked"
    CONFIRM_CHECK = "confirm_check"
    WRONG_AMOUNT_WAITING = "wrong_amount_waiting"


class AmlLinkStatus(StrEnum):
    """
    AML link statuses.

    doc https://doc.heleket.hk/methods/payments/aml-links
    """

    INIT = "init"
    PENDING = "pending"
    COMPLETED = "completed"
    EXPIRED = "expired"


class PayoutStatus(StrEnum):
    """
    Payout statuses.

    doc https://doc.heleket.hk/methods/payouts/payout-statuses
    """

    SYSTEM_FAIL = "system_fail"
    PROCESS = "process"
    CANCEL = "cancel"
    CHECK = "check"
    PAID = "paid"
    FAIL = "fail"


class StaticWalletStatus(StrEnum):
    """
    Static wallet statuses.

    doc https://doc.heleket.hk/methods/payments/testing-webhook#testing_wallet
    """

    BLOCKED = "blocked"
    ACTIVE = "active"
    IN_ACTIVE = "in_active"
    PROCESS = "process"
    CHECK = "check"
    PAID = "paid"
    PAID_OVER = "paid_over"
    FAIL = "fail"
    WRONG_AMOUNT = "wrong_amount"
    CANCEL = "cancel"
    SYSTEM_FAIL = "system_fail"
    REFUND_PROCESS = "refund_process"
    REFUND_FAIL = "refund_fail"
    REFUND_PAID = "refund_paid"
    LOCKED = "locked"


class Priority(StrEnum):
    """
    Payout priority.

    The priority affects the withdrawal fee and is only applied to the BTC, ETH, POLYGON and BSC networks.

    doc https://doc.heleket.hk/methods/payouts/creating-payout
    """

    RECOMMENDED = "recommended"
    ECONOMY = "economy"
    HIGH = "high"
    HIGHEST = "highest"


class Lifetime(IntEnum):
    """
    Payment time to live in seconds.

    The allowed range is from 5 minutes (300 seconds) to 12 hours
    (43200 seconds). The default is one hour.

    doc https://doc.heleket.hk/methods/payments/creating-invoice
    """

    MINUTE_5 = 300  # min value for lifetime
    MINUTE_10 = 600
    MINUTE_15 = 900
    MINUTE_20 = 1200
    MINUTE_25 = 1500
    MINUTE_30 = 1800
    MINUTE_35 = 2100
    MINUTE_40 = 2400
    MINUTE_45 = 2700
    MINUTE_50 = 3000
    MINUTE_55 = 3300
    HOUR_1 = 3600  # default value for lifetime
    HOUR_2 = 7200
    HOUR_3 = 10800
    HOUR_4 = 14400
    HOUR_5 = 18000
    HOUR_6 = 21600
    HOUR_7 = 25200
    HOUR_8 = 28800
    HOUR_9 = 32400
    HOUR_10 = 36000
    HOUR_11 = 39600
    HOUR_12 = 43200  # max value for lifetime


class Theme(StrEnum):
    """Payment form UI theme."""

    DARK = "dark"
    LIGHT = "light"
