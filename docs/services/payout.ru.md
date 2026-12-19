# PayoutService

`PayoutService` отвечает за выплаты и переводы: создание выплат, расчёт суммы вывода,
перемещение средств между бизнес- и персональным кошельками, а также историю выплат.

## Требования

- `payout_api_key`, переданный в `HeleketClient`.

Выплаты через API выполняются только с балансов **бизнес-кошелька**.

!!! note
    Метод `test_webhook()` подписывается payment-ключом, поэтому для тестовых вебхуков
    выплат клиенту также нужен `payment_api_key`.

## Получение сервиса

```python
from aioheleket import HeleketClient

client = HeleketClient(
    merchant_id="<merchant_id>",
    payout_api_key="<payout_api_key>",
)
payout_service = client.payout_service()
```

## Методы

| aioheleket метод | HeleketAPI метод |
| --- | --- |
| `PayoutService.create_invoice()` | `/payout` |
| `PayoutService.calc()` | `/payout/calc` |
| `PayoutService.transfer_to_personal_wallet()` | `/transfer/to-personal` |
| `PayoutService.transfer_to_business_wallet()` | `/transfer/to-business` |
| `PayoutService.payout_info()` | `/payout/info` |
| `PayoutService.payout_history()` | `/payout/list` |
| `PayoutService.services_info()` | `/payout/services` |
| `PayoutService.test_webhook()` | `/test-webhook/payout` |

## Создание выплаты

```python
import asyncio

from aioheleket import CryptoCurrency, HeleketClient, Network, Priority


async def main() -> None:
    client = HeleketClient(
        merchant_id="<merchant_id>",
        payout_api_key="<payout_api_key>",
    )
    payout_service = client.payout_service()

    payout = await payout_service.create_invoice(
        amount="4",
        currency=CryptoCurrency.USDT,
        network=Network.TRON,
        order_id="payout_3331",
        address="<recipient_wallet_address>",
        is_subtract=False,
        priority=Priority.RECOMMENDED,
    )
    print(payout.uuid)
    print(payout.status)
    print(payout.txid)

    await client.close_session()


if __name__ == "__main__":
    asyncio.run(main())
```

`is_subtract=True` — комиссия за вывод списывается с вашего баланса;
`is_subtract=False` — из суммы выплаты.

Если `currency` — фиатная валюта (например, `FiatCurrency.USD`), обязателен `to_currency`.
`from_currency` позволяет конвертировать вывод с баланса USDT (поддерживается только USDT).
Для TON в `memo` можно передать дополнительный идентификатор получателя. `priority` влияет на
комиссию за вывод и применяется только для сетей BTC, ETH, POLYGON и BSC.

!!! warning "Лимиты `order_id` различаются между методами"
    `create_invoice()` принимает `order_id` длиной до 100 символов, а `payout_info()` —
    только до 32 символов. SDK проверяет локально только допустимые символы; ограничения длины
    контролирует Heleket. Если позже вы планируете искать выплату по `order_id`, держите его
    длину в пределах 32 символов.

## Расчёт суммы вывода

```python
calculation = await payout_service.calc(
    amount="4",
    address="<recipient_wallet_address>",
    currency=CryptoCurrency.USDT,
    is_subtract=False,
    network=Network.TRON,
)
print(calculation.commission)
print(calculation.merchant_amount)
print(calculation.payout_amount)
```

## Переводы между кошельками

```python
to_personal = await payout_service.transfer_to_personal_wallet(
    amount="4",
    currency=CryptoCurrency.USDT,
)
print(to_personal.user_wallet_transaction_uuid)
print(to_personal.user_wallet_balance)

to_business = await payout_service.transfer_to_business_wallet(
    amount="4",
    currency=CryptoCurrency.USDT,
)
print(to_business.merchant_transaction_uuid)
print(to_business.merchant_balance)
```

Оба метода ожидают код криптовалюты (например, `CryptoCurrency.USDT`).

## Информация и история выплат

```python
payout = await payout_service.payout_info(order_id="payout_3331")
# или
payout = await payout_service.payout_info(uuid="<payout_uuid>")

history = await payout_service.payout_history()
for item in history.items:
    print(item.uuid, item.status, item.amount)

# Следующая страница (cursor отправляется query-параметром)
if history.paginate.nextCursor:
    next_page = await payout_service.payout_history(cursor=history.paginate.nextCursor)

# Доступные сервисы выплат: валюты, сети, лимиты и комиссии
services = await payout_service.services_info()
```

Если в `payout_info()` переданы и `uuid`, и `order_id`, выплата идентифицируется по
`order_id`. Если не передан ни один из них, Pydantic выбросит `ValidationError` локально.

`date_from` и `date_to` в `payout_history()` форматируются как `%Y-%m-%d %H:%M:%S` без
часового пояса. Heleket работает в UTC+3, поэтому передавайте даты в этом часовом поясе.

## Тестовый вебхук

`test_webhook()` отправляет тестовый вебхук выплаты на `url_callback` и возвращает пустой
список:

```python
result = await payout_service.test_webhook(
    url_callback="https://example.com/heleket/webhook",
    currency=CryptoCurrency.USDT,
    network=Network.TRON,
    order_id="payout_3331",
)
print(result)  # []
```

`status` по умолчанию равен `PayoutStatus.PAID`. `uuid` и `order_id` необязательны; если не
передать ни один из них, Heleket отправит тестовый вебхук для тестовой выплаты.

Этот запрос авторизуется payment-ключом, поэтому у клиента должны быть и
`payout_api_key`, и `payment_api_key`. Проверка входящих вебхуков описана в разделе
[Вебхуки](../webhooks.md).
