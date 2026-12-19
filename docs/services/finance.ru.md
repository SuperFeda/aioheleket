# FinanceService

`FinanceService` предоставляет финансовые данные только для чтения: балансы пользователя и
мерчанта, а также обменные курсы для валюты.

## Требования

- `payment_api_key`, переданный в `HeleketClient`.

## Получение сервиса

```python
from aioheleket import HeleketClient

client = HeleketClient(
    merchant_id="<merchant_id>",
    payment_api_key="<payment_api_key>",
)
finance_service = client.finance_service()
```

## Методы

| aioheleket метод | HeleketAPI метод |
| --- | --- |
| `FinanceService.balance()` | `/balance` |
| `FinanceService.exchange_rate()` | `/exchange-rate/{currency}/list` |

## Баланс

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

    print("--- Баланс пользователя")
    for item in balance.user:
        print(item.currency_code, item.crypto_balance, item.usd_balance, item.uuid)

    print("--- Баланс мерчанта")
    for item in balance.merchant:
        print(item.currency_code, item.crypto_balance, item.usd_balance, item.uuid)

    await client.close_session()


if __name__ == "__main__":
    asyncio.run(main())
```

`balance()` возвращает объект `Balance` с двумя списками: `user` и `merchant`.
Каждый элемент — `CurrencyBalance` с полями `currency_code`, `crypto_balance`,
`usd_balance` и `uuid`.

!!! note
    Если API вернёт пустой или неожиданный payload баланса, `balance()` выбросит
    `HeleketAPIError`.

## Обменные курсы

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

`exchange_rate()` принимает один аргумент — базовую валюту. Возвращает список объектов
`Course`; у каждого есть `from_`, `to` и `course`.
