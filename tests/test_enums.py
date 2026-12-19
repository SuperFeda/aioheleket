from aioheleket.enums import (
    AmlLinkStatus,
    CourseSource,
    CryptoCurrency,
    FiatCurrency,
    Network,
    PaymentStatus,
    PayoutStatus,
    Priority,
    StaticWalletStatus,
    Theme,
)


class TestPaymentStatus:
    def test_values(self) -> None:
        assert PaymentStatus.PROCESS.value == "process"
        assert PaymentStatus.CHECK.value == "check"
        assert PaymentStatus.PAID.value == "paid"
        assert PaymentStatus.PAID_OVER.value == "paid_over"
        assert PaymentStatus.FAIL.value == "fail"
        assert PaymentStatus.CANCEL.value == "cancel"
        assert PaymentStatus.SYSTEM_FAIL.value == "system_fail"
        assert PaymentStatus.REFUND_PROCESS.value == "refund_process"
        assert PaymentStatus.REFUND_FAIL.value == "refund_fail"
        assert PaymentStatus.REFUND_PAID.value == "refund_paid"
        assert PaymentStatus.LOCKED.value == "locked"
        assert PaymentStatus.CONFIRM_CHECK.value == "confirm_check"
        assert PaymentStatus.WRONG_AMOUNT.value == "wrong_amount"
        assert PaymentStatus.WRONG_AMOUNT_WAITING.value == "wrong_amount_waiting"

    def test_is_str(self) -> None:
        assert isinstance(PaymentStatus.PROCESS, str)
        assert isinstance(PaymentStatus.CHECK, str)
        assert isinstance(PaymentStatus.PAID, str)
        assert isinstance(PaymentStatus.PAID_OVER, str)
        assert isinstance(PaymentStatus.FAIL, str)
        assert isinstance(PaymentStatus.CANCEL, str)
        assert isinstance(PaymentStatus.SYSTEM_FAIL, str)
        assert isinstance(PaymentStatus.REFUND_PROCESS, str)
        assert isinstance(PaymentStatus.REFUND_FAIL, str)
        assert isinstance(PaymentStatus.REFUND_PAID, str)
        assert isinstance(PaymentStatus.LOCKED, str)
        assert isinstance(PaymentStatus.CONFIRM_CHECK, str)
        assert isinstance(PaymentStatus.WRONG_AMOUNT, str)
        assert isinstance(PaymentStatus.WRONG_AMOUNT_WAITING, str)


class TestPayoutStatus:
    def test_values(self) -> None:
        assert PayoutStatus.SYSTEM_FAIL.value == "system_fail"
        assert PayoutStatus.PROCESS.value == "process"
        assert PayoutStatus.CANCEL.value == "cancel"
        assert PayoutStatus.CHECK.value == "check"
        assert PayoutStatus.PAID.value == "paid"
        assert PayoutStatus.FAIL.value == "fail"

    def test_is_str(self) -> None:
        assert isinstance(PayoutStatus.SYSTEM_FAIL, str)
        assert isinstance(PayoutStatus.PROCESS, str)
        assert isinstance(PayoutStatus.CANCEL, str)
        assert isinstance(PayoutStatus.CHECK, str)
        assert isinstance(PayoutStatus.PAID, str)
        assert isinstance(PayoutStatus.FAIL, str)


class TestStaticWalletStatus:
    def test_values(self) -> None:
        assert StaticWalletStatus.BLOCKED.value == "blocked"
        assert StaticWalletStatus.ACTIVE.value == "active"
        assert StaticWalletStatus.IN_ACTIVE.value == "in_active"
        assert StaticWalletStatus.PROCESS.value == "process"
        assert StaticWalletStatus.CHECK.value == "check"
        assert StaticWalletStatus.PAID.value == "paid"
        assert StaticWalletStatus.PAID_OVER.value == "paid_over"
        assert StaticWalletStatus.FAIL.value == "fail"
        assert StaticWalletStatus.WRONG_AMOUNT.value == "wrong_amount"
        assert StaticWalletStatus.CANCEL.value == "cancel"
        assert StaticWalletStatus.SYSTEM_FAIL.value == "system_fail"
        assert StaticWalletStatus.REFUND_PROCESS.value == "refund_process"
        assert StaticWalletStatus.REFUND_FAIL.value == "refund_fail"
        assert StaticWalletStatus.REFUND_PAID.value == "refund_paid"
        assert StaticWalletStatus.LOCKED.value == "locked"

    def test_is_str(self) -> None:
        assert isinstance(StaticWalletStatus.BLOCKED, str)
        assert isinstance(StaticWalletStatus.ACTIVE, str)
        assert isinstance(StaticWalletStatus.IN_ACTIVE, str)
        assert isinstance(StaticWalletStatus.PROCESS, str)
        assert isinstance(StaticWalletStatus.CHECK, str)
        assert isinstance(StaticWalletStatus.PAID, str)
        assert isinstance(StaticWalletStatus.PAID_OVER, str)
        assert isinstance(StaticWalletStatus.FAIL, str)
        assert isinstance(StaticWalletStatus.WRONG_AMOUNT, str)
        assert isinstance(StaticWalletStatus.CANCEL, str)
        assert isinstance(StaticWalletStatus.SYSTEM_FAIL, str)
        assert isinstance(StaticWalletStatus.REFUND_PROCESS, str)
        assert isinstance(StaticWalletStatus.REFUND_FAIL, str)
        assert isinstance(StaticWalletStatus.REFUND_PAID, str)
        assert isinstance(StaticWalletStatus.LOCKED, str)


class TestAmlLinkStatus:
    def test_values(self) -> None:
        assert AmlLinkStatus.INIT.value == "init"
        assert AmlLinkStatus.PENDING.value == "pending"
        assert AmlLinkStatus.COMPLETED.value == "completed"
        assert AmlLinkStatus.EXPIRED.value == "expired"

    def test_is_str(self) -> None:
        assert isinstance(AmlLinkStatus.INIT, str)
        assert isinstance(AmlLinkStatus.PENDING, str)
        assert isinstance(AmlLinkStatus.COMPLETED, str)
        assert isinstance(AmlLinkStatus.EXPIRED, str)


class TestTheme:
    def test_values(self) -> None:
        assert Theme.DARK.value == "dark"
        assert Theme.LIGHT.value == "light"

    def test_is_str(self) -> None:
        assert isinstance(Theme.DARK, str)
        assert isinstance(Theme.LIGHT, str)


class TestPriority:
    def test_values(self) -> None:
        assert Priority.RECOMMENDED.value == "recommended"
        assert Priority.ECONOMY.value == "economy"
        assert Priority.HIGH.value == "high"
        assert Priority.HIGHEST.value == "highest"

    def test_is_str(self) -> None:
        assert isinstance(Priority.RECOMMENDED, str)
        assert isinstance(Priority.ECONOMY, str)
        assert isinstance(Priority.HIGH, str)
        assert isinstance(Priority.HIGHEST, str)


class TestCourseSource:
    def test_values(self) -> None:
        assert CourseSource.EXMO.value == "Exmo"
        assert CourseSource.KUCOIN.value == "Kucoin"
        assert CourseSource.BINANCE.value == "Binance"
        assert CourseSource.BINANCEP2P.value == "BinanceP2P"

    def test_is_str(self) -> None:
        assert isinstance(CourseSource.EXMO, str)
        assert isinstance(CourseSource.KUCOIN, str)
        assert isinstance(CourseSource.BINANCE, str)
        assert isinstance(CourseSource.BINANCEP2P, str)


class TestNetwork:
    def test_values(self) -> None:
        assert Network.AVALANCHE.value == "AVALANCHE"
        assert Network.ARBITRUM.value == "ARBITRUM"
        assert Network.POLYGON.value == "POLYGON"
        assert Network.TRON.value == "TRON"
        assert Network.DASH.value == "DASH"
        assert Network.DOGE.value == "DOGE"
        assert Network.ETH.value == "ETH"
        assert Network.BCH.value == "BCH"
        assert Network.BSC.value == "BSC"
        assert Network.BTC.value == "BTC"
        assert Network.LTC.value == "LTC"
        assert Network.SOL.value == "SOL"
        assert Network.TON.value == "TON"
        assert Network.XMR.value == "XMR"

    def test_is_str(self) -> None:
        assert isinstance(Network.AVALANCHE, str)
        assert isinstance(Network.ARBITRUM, str)
        assert isinstance(Network.POLYGON, str)
        assert isinstance(Network.TRON, str)
        assert isinstance(Network.DASH, str)
        assert isinstance(Network.DOGE, str)
        assert isinstance(Network.ETH, str)
        assert isinstance(Network.BCH, str)
        assert isinstance(Network.BSC, str)
        assert isinstance(Network.BTC, str)
        assert isinstance(Network.LTC, str)
        assert isinstance(Network.SOL, str)
        assert isinstance(Network.TON, str)
        assert isinstance(Network.XMR, str)


class TestCryptoCurrency:
    def test_values(self) -> None:
        assert CryptoCurrency.VERSE.value == "VERSE"
        assert CryptoCurrency.HMSTR.value == "HMSTR"
        assert CryptoCurrency.GRAM.value == "GRAM"
        assert CryptoCurrency.CGPT.value == "CGPT"
        assert CryptoCurrency.AVAX.value == "AVAX"
        assert CryptoCurrency.DASH.value == "DASH"
        assert CryptoCurrency.DOGE.value == "DOGE"
        assert CryptoCurrency.SHIB.value == "SHIB"
        assert CryptoCurrency.USDC.value == "USDC"
        assert CryptoCurrency.USDT.value == "USDT"
        assert CryptoCurrency.BCH.value == "BCH"
        assert CryptoCurrency.BNB.value == "BNB"
        assert CryptoCurrency.BTC.value == "BTC"
        assert CryptoCurrency.DAI.value == "DAI"
        assert CryptoCurrency.ETH.value == "ETH"
        assert CryptoCurrency.LTC.value == "LTC"
        assert CryptoCurrency.POL.value == "POL"
        assert CryptoCurrency.SOL.value == "SOL"
        assert CryptoCurrency.TON.value == "TON"
        assert CryptoCurrency.TRX.value == "TRX"
        assert CryptoCurrency.XMR.value == "XMR"

    def test_is_str(self) -> None:
        assert isinstance(CryptoCurrency.VERSE, str)
        assert isinstance(CryptoCurrency.HMSTR, str)
        assert isinstance(CryptoCurrency.GRAM, str)
        assert isinstance(CryptoCurrency.CGPT, str)
        assert isinstance(CryptoCurrency.AVAX, str)
        assert isinstance(CryptoCurrency.DASH, str)
        assert isinstance(CryptoCurrency.DOGE, str)
        assert isinstance(CryptoCurrency.SHIB, str)
        assert isinstance(CryptoCurrency.USDC, str)
        assert isinstance(CryptoCurrency.USDT, str)
        assert isinstance(CryptoCurrency.BCH, str)
        assert isinstance(CryptoCurrency.BNB, str)
        assert isinstance(CryptoCurrency.BTC, str)
        assert isinstance(CryptoCurrency.DAI, str)
        assert isinstance(CryptoCurrency.ETH, str)
        assert isinstance(CryptoCurrency.LTC, str)
        assert isinstance(CryptoCurrency.POL, str)
        assert isinstance(CryptoCurrency.SOL, str)
        assert isinstance(CryptoCurrency.TON, str)
        assert isinstance(CryptoCurrency.TRX, str)
        assert isinstance(CryptoCurrency.XMR, str)


class TestFiatCurrency:
    def test_values(self) -> None:
        assert FiatCurrency.RUB.value == "RUB"
        assert FiatCurrency.BYN.value == "BYN"
        assert FiatCurrency.UAH.value == "UAH"
        assert FiatCurrency.KZT.value == "KZT"
        assert FiatCurrency.UZS.value == "UZS"
        assert FiatCurrency.AZN.value == "AZN"
        assert FiatCurrency.KGS.value == "KGS"
        assert FiatCurrency.TJS.value == "TJS"
        assert FiatCurrency.TMT.value == "TMT"
        assert FiatCurrency.AMD.value == "AMD"
        assert FiatCurrency.USD.value == "USD"
        assert FiatCurrency.EUR.value == "EUR"
        assert FiatCurrency.GBP.value == "GBP"
        assert FiatCurrency.JPY.value == "JPY"
        assert FiatCurrency.CHF.value == "CHF"
        assert FiatCurrency.CAD.value == "CAD"
        assert FiatCurrency.CNY.value == "CNY"
        assert FiatCurrency.HKD.value == "HKD"
        assert FiatCurrency.KRW.value == "KRW"
        assert FiatCurrency.SEK.value == "SEK"
        assert FiatCurrency.NOK.value == "NOK"
        assert FiatCurrency.DKK.value == "DKK"
        assert FiatCurrency.PLN.value == "PLN"
        assert FiatCurrency.CZK.value == "CZK"
        assert FiatCurrency.TRY.value == "TRY"
        assert FiatCurrency.INR.value == "INR"
        assert FiatCurrency.BRL.value == "BRL"
        assert FiatCurrency.MXN.value == "MXN"
        assert FiatCurrency.ZAR.value == "ZAR"
        assert FiatCurrency.MYR.value == "MYR"
        assert FiatCurrency.IDR.value == "IDR"
        assert FiatCurrency.PHP.value == "PHP"
        assert FiatCurrency.VND.value == "VND"

    def test_is_str(self) -> None:
        assert isinstance(FiatCurrency.RUB, str)
        assert isinstance(FiatCurrency.BYN, str)
        assert isinstance(FiatCurrency.UAH, str)
        assert isinstance(FiatCurrency.KZT, str)
        assert isinstance(FiatCurrency.UZS, str)
        assert isinstance(FiatCurrency.AZN, str)
        assert isinstance(FiatCurrency.KGS, str)
        assert isinstance(FiatCurrency.TJS, str)
        assert isinstance(FiatCurrency.TMT, str)
        assert isinstance(FiatCurrency.AMD, str)
        assert isinstance(FiatCurrency.USD, str)
        assert isinstance(FiatCurrency.EUR, str)
        assert isinstance(FiatCurrency.GBP, str)
        assert isinstance(FiatCurrency.JPY, str)
        assert isinstance(FiatCurrency.CHF, str)
        assert isinstance(FiatCurrency.CAD, str)
        assert isinstance(FiatCurrency.CNY, str)
        assert isinstance(FiatCurrency.HKD, str)
        assert isinstance(FiatCurrency.KRW, str)
        assert isinstance(FiatCurrency.SEK, str)
        assert isinstance(FiatCurrency.NOK, str)
        assert isinstance(FiatCurrency.DKK, str)
        assert isinstance(FiatCurrency.PLN, str)
        assert isinstance(FiatCurrency.CZK, str)
        assert isinstance(FiatCurrency.TRY, str)
        assert isinstance(FiatCurrency.INR, str)
        assert isinstance(FiatCurrency.BRL, str)
        assert isinstance(FiatCurrency.MXN, str)
        assert isinstance(FiatCurrency.ZAR, str)
        assert isinstance(FiatCurrency.MYR, str)
        assert isinstance(FiatCurrency.IDR, str)
        assert isinstance(FiatCurrency.PHP, str)
        assert isinstance(FiatCurrency.VND, str)
