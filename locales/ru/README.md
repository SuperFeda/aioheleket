<div align="center">

# aioheleket

Асинхронная Python-библиотека для API криптоплатежей [Heleket](https://heleket.hk).

[RU](https://github.com/SuperFeda/aioheleket/blob/v2.x/locales/ru/README.md) · [EN](https://github.com/SuperFeda/aioheleket/blob/v2.x/README.md)

[PyPI](https://pypi.org/project/aioheleket/) · [Примеры](https://github.com/SuperFeda/aioheleket/tree/v2.x/examples) · [документация Heleket API](https://doc.heleket.hk) · [документация aioheleket](https://superfeda.github.io/aioheleket/)

</div>

```shell
pip install aioheleket
```

```shell
uv add aioheleket
```

## Возможности

### Создание платежа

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

### Перевод денег из бизнес-кошелька на персональный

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

### Создание статического кошелька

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

### Просмотр баланса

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

    print("--- Баланс пользователя")
    for i, balance_info in enumerate(balance.user, 1):
        print(f"{i}) {balance_info.currency_code}\nСумма: {balance_info.crypto_balance}\nСумма в USD: {balance_info.usd_balance}\nUUID: {balance_info.uuid}\n")

    print("\n--- Баланс мерчанта")
    for i, balance_info in enumerate(balance.merchant, 1):
        print(f"{i}) {balance_info.currency_code}\nСумма: {balance_info.crypto_balance}\nСумма в USD: {balance_info.usd_balance}\nUUID: {balance_info.uuid}\n")

    await client.close_session()  # <!>


if __name__ == "__main__":
    asyncio.run(main())
```

### Получение обменных курсов

```python
import asyncio
from aioheleket import HeleketClient, CryptoCurrency


async def main() -> None:
    client = HeleketClient(
        merchant_id="<merchant_id>",
        payment_api_key="<payment_api_key>"
    )
    finance_service = client.finance_service()

    print("\n--- Все обменные курсы BTC")
    all_btc_rates = await finance_service.exchange_rate(CryptoCurrency.BTC)
    for i, rate in enumerate(all_btc_rates, 1):
        print(f"{i}) {rate.to}: {rate.course}")

    await client.close_session()  # <!>


if __name__ == "__main__":
    asyncio.run(main())
```

### Использование контекстного менеджера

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

## Быстрый старт

Для создания клиента используйте класс `aioheleket.HeleketClient`. Он принимает аргументы:
- `merchant_id` - ID мерчанта;
- `payout_api_key` - API ключ выплат;
- `payment_api_key` - API ключ платежей;
- `api_url` - URL-адрес API Heleket (`https://api.heleket.hk/v1`);
- `session_config` - конфигурация сессии (`aioheleket.session.SessionConfig`);
- `session` - своя реализация обработки запросов, основанная на абстрактном классе `aioheleket.typings.base.BaseSession`. Если используете свою реализацию, то передавать параметры `api_url` и `session_config` не нужно.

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

Для работы с Heleket API нужно создать сервис, с помощью которого будет происходить взаимодействие с <u>определенной</u> сущностью Heleket. Чтобы сделать это, нужно обратиться к экземпляру клиента и вызвать соответствующий метод:

- `payment_service()` - сервис для работы с платежами. (Обязательно наличие `payment_api_key`)
- `payout_service()` - сервис для работы с выплатами. (Обязательно наличие `payout_api_key`)
- `static_wallet_service()` - сервис для взаимодействия со статическим кошельком. (Обязательно наличие `payment_api_key`)
- `finance_service()` - сервис для получения данных о балансе и обменных курсах. (Обязательно наличие `payment_api_key`)

Пример с `payment_service` и [созданием нового платежа](https://doc.heleket.hk/ru/methods/payments/creating-invoice):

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
> Имейте в виду, при многократном создании одного и того же сервиса вам будет возвращаться тот экземпляр сервиса, что был создан в самый первый раз.

> [!IMPORTANT]
> Все возвращаемые объекты - это неизменяемые Pydantic модели.
