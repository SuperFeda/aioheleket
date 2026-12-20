<div align="center">

# aioheleket

Asyncio Python SDK for the [Heleket](https://heleket.hk) cryptocurrency payment API.

[RU](https://github.com/SuperFeda/aioheleket/blob/v2.x/locales/ru/README.md) · [EN](https://github.com/SuperFeda/aioheleket/blob/v2.x/README.md)

[PyPI](https://pypi.org/project/aioheleket/) · [Examples](https://github.com/SuperFeda/aioheleket/tree/v2.x/examples) · [Heleket API Documentation](https://doc.heleket.hk) · [aioheleket Documentation](https://superfeda.github.io/aioheleket/)

</div>

```shell
pip install aioheleket
```

```shell
uv add aioheleket
```

## Features

### Creating a payment

```python
import asyncio
from aioheleket import HeleketClient, CryptoCurrency, Network, Lifetime


async def main() -> None:
    client = HeleketClient(
        merchant_id="<merchant_id>",
        payment_api_key="<payment_api_key>"
    )
    payment_service = client.payment_service()

    payment = await payment_service.create_invoice(
        currency=CryptoCurrency.USDT,
        network=Network.ETH,
        order_id="order_3331",
        amount="2",
        lifetime=Lifetime.HOUR_5
    )
    print(payment.url, payment.uuid, payment.address)

    await client.close_session()  # <!>


if __name__ == "__main__":
    asyncio.run(main())
```

### Transferring funds from a business wallet to a personal wallet

```python
import asyncio
from aioheleket import HeleketClient, CryptoCurrency


async def main() -> None:
    client = HeleketClient(
        merchant_id="<merchant_id>",
        payout_api_key="<payout_api_key>"
    )
    payout_service = client.payout_service()

    transfer = await payout_service.transfer_to_personal_wallet(
        currency=CryptoCurrency.USDT,
        amount="4"
    )
    print(transfer.user_wallet_transaction_uuid, transfer.user_wallet_balance)

    await client.close_session()  # <!>


if __name__ == "__main__":
    asyncio.run(main())
```

### Creating a static wallet

```python
import asyncio
from aioheleket import HeleketClient, Network, CryptoCurrency


async def main() -> None:
    client = HeleketClient(
        merchant_id="<merchant_id>",
        payment_api_key="<payment_api_key>"
    )
    wallet_service = client.static_wallet_service()

    wallet = await wallet_service.create_wallet(
        currency=CryptoCurrency.USDT,
        network=Network.ETH,
        order_id="wal_usdt"
    )
    print(wallet.uuid, wallet.url)

    await client.close_session()  # <!>


if __name__ == "__main__":
    asyncio.run(main())
```

### Checking the balance

```python
import asyncio
from aioheleket import HeleketClient


async def main() -> None:
    client = HeleketClient(
        merchant_id="<merchant_id>",
        payment_api_key="<payment_api_key>"
    )
    finance_service = client.finance_service()

    balance = await finance_service.balance()

    print("--- User balance")
    for i, balance_info in enumerate(balance.user, 1):
        print(f"{i}) {balance_info.currency_code}\nAmount: {balance_info.crypto_balance}\nAmount in USD: {balance_info.usd_balance}\nUUID: {balance_info.uuid}\n")

    print("\n--- Merchant balance")
    for i, balance_info in enumerate(balance.merchant, 1):
        print(f"{i}) {balance_info.currency_code}\nAmount: {balance_info.crypto_balance}\nAmount in USD: {balance_info.usd_balance}\nUUID: {balance_info.uuid}\n")

    await client.close_session()  # <!>


if __name__ == "__main__":
    asyncio.run(main())
```

### Getting exchange rates

```python
import asyncio
from aioheleket import HeleketClient, CryptoCurrency


async def main() -> None:
    client = HeleketClient(
        merchant_id="<merchant_id>",
        payment_api_key="<payment_api_key>"
    )
    finance_service = client.finance_service()

    print("\n--- All BTC exchange rates")
    all_btc_rates = await finance_service.exchange_rate(CryptoCurrency.BTC)
    for i, rate in enumerate(all_btc_rates, 1):
        print(f"{i}) {rate.to}: {rate.course}")

    await client.close_session()  # <!>


if __name__ == "__main__":
    asyncio.run(main())
```

### Using an asynchronous context manager

```python
import asyncio
from aioheleket import HeleketClient


async def main() -> None:
    async with HeleketClient(
            merchant_id="<merchant_id>",
            payment_api_key="<payment_api_key>"
    ) as client:
        finance_service = client.finance_service()
        ...


if __name__ == "__main__":
    asyncio.run(main())
```

## Quick Start

To create a client, use the `aioheleket.HeleketClient` class. It accepts the following arguments:

- `merchant_id` - Merchant ID;
- `payout_api_key` - Payout API key;
- `payment_api_key` - Payment API key;
- `api_url` - Heleket API URL (`https://api.heleket.hk/v1`);
- `session_config` - Session configuration (`aioheleket.session.SessionConfig`);
- `session` - A custom request-handling implementation based on the `aioheleket.typings.base.BaseSession` abstract class. If you provide your own implementation, you do not need to pass `api_url` or `session_config`.

```python
import asyncio
from aioheleket import HeleketClient


async def main() -> None:
    client = HeleketClient(
        merchant_id="<merchant_id>",
        payout_api_key="<payout_api_key>",
        payment_api_key="<payment_api_key>"
    )
    ...

    await client.close_session()  # <!>


if __name__ == "__main__":
    asyncio.run(main())
```

To work with the Heleket API, you need to create a service that provides access to a specific Heleket entity. To do this, call the corresponding method on the client instance:

- `payment_service()` - A service for working with payments. (`payment_api_key` is required.)
- `payout_service()` - A service for working with payouts. (`payout_api_key` is required.)
- `static_wallet_service()` - A service for managing static wallets. (`payment_api_key` is required.)
- `finance_service()` - A service for retrieving balance and exchange rate information. (`payment_api_key` is required.)

Here is an example of using `payment_service` to [create a new payment](https://doc.heleket.hk/ru/methods/payments/creating-invoice):

```python
import asyncio
from aioheleket import HeleketClient


async def main() -> None:
    client = HeleketClient(
        merchant_id="<merchant_id>",
        payment_api_key="<payment_api_key>"
    )
    payment_service = client.payment_service()

    payment = await payment_service.create_invoice(
        amount="2",
        currency="USDT",
        network="ETH",
        order_id="orderid_2usdt",
        lifetime=5_000
    )
    print(payment)

    await client.close_session()  # <!>


if __name__ == "__main__":
    asyncio.run(main())
```

> [!NOTE]
> Please note that when creating the same service multiple times, the client returns the instance that was created first.

> [!IMPORTANT]
> All returned objects are immutable Pydantic models.
