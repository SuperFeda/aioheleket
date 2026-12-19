# FinanceService

`FinanceService` provides read-only financial data: user and merchant balances, and exchange
rates for a currency.

## Requirements

- `payment_api_key` passed to `HeleketClient`.

## Getting the service

```python
from aioheleket import HeleketClient

client = HeleketClient(
    merchant_id="<merchant_id>",
    payment_api_key="<payment_api_key>",
)
finance_service = client.finance_service()
```

## Methods

| aioheleket method | HeleketAPI method |
| --- | --- |
| `FinanceService.balance()` | `/balance` |
| `FinanceService.exchange_rate()` | `/exchange-rate/{currency}/list` |

## Balance

```python
import asyncio

from aioheleket import HeleketClient


async def main() -> None:
    client = HeleketClient(
        merchant_id="<merchant_id>",
        payment_api_key="<payment_api_key>",
    )
    finance_service = client.finance_service()

    balance = await finance_service.balance()

    print("--- User balance")
    for item in balance.user:
        print(item.currency_code, item.crypto_balance, item.usd_balance, item.uuid)

    print("--- Merchant balance")
    for item in balance.merchant:
        print(item.currency_code, item.crypto_balance, item.usd_balance, item.uuid)

    await client.close_session()


if __name__ == "__main__":
    asyncio.run(main())
```

`balance()` returns a `Balance` object with two lists: `user` and `merchant`.
Each entry is a `CurrencyBalance` with `currency_code`, `crypto_balance`, `usd_balance`
and `uuid`.

!!! note
    If the API returns an empty or unexpected balance payload, `balance()` raises
    `HeleketAPIError`.

## Exchange rates

```python
import asyncio

from aioheleket import CryptoCurrency, HeleketClient


async def main() -> None:
    client = HeleketClient(
        merchant_id="<merchant_id>",
        payment_api_key="<payment_api_key>",
    )
    finance_service = client.finance_service()

    rates = await finance_service.exchange_rate(CryptoCurrency.BTC)
    for rate in rates:
        print(rate.from_, "->", rate.to, "=", rate.course)

    await client.close_session()


if __name__ == "__main__":
    asyncio.run(main())
```

`exchange_rate()` accepts a single argument — the base currency. It returns a list of
`Course` objects; each has `from_`, `to` and `course`.
