# PaymentService

`PaymentService` отвечает за инвойсы (платежи): создание, проверку статуса, возвраты,
AML-ссылки, QR-коды, историю платежей и скидки.

## Требования

- `payment_api_key`, переданный в `HeleketClient`.

!!! note
    Метод `refund_payment()` отправляется с payout-ключом, поэтому для возвратов клиенту
    также нужен `payout_api_key`.

## Получение сервиса

```python
from aioheleket import HeleketClient

client = HeleketClient(
    merchant_id="<merchant_id>",
    payment_api_key="<payment_api_key>",
)
payment_service = client.payment_service()
```

## Методы

| aioheleket метод | HeleketAPI метод |
| --- | --- |
| `PaymentService.create_invoice()` | `/payment` |
| `PaymentService.payment_info()` | `/payment/info` |
| `PaymentService.get_aml_links()` | `/payment/aml-links` |
| `PaymentService.generate_qr_code()` | `/payment/qr` |
| `PaymentService.refund_payment()` | `/payment/refund` |
| `PaymentService.payment_history()` | `/payment/list` |
| `PaymentService.services_info()` | `/payment/services` |
| `PaymentService.discount_list()` | `/payment/discount/list` |
| `PaymentService.set_discount()` | `/payment/discount/set` |
| `PaymentService.test_webhook()` | `/test-webhook/payment` |
| `PaymentService.resend_webhook()` | `/payment/resend` |

## Создание инвойса

```python
import asyncio

from aioheleket import CryptoCurrency, HeleketClient, Lifetime, Network


async def main() -> None:
    client = HeleketClient(
        merchant_id="<merchant_id>",
        payment_api_key="<payment_api_key>",
    )
    payment_service = client.payment_service()

    payment = await payment_service.create_invoice(
        amount="2",
        currency=CryptoCurrency.USDT,
        network=Network.ETH,
        order_id="order_3331",
        lifetime=Lifetime.HOUR_5,
        url_callback="https://example.com/heleket/webhook",
    )
    print(payment.uuid)
    print(payment.url)
    print(payment.address)
    print(payment.payment_status)

    await client.close_session()


if __name__ == "__main__":
    asyncio.run(main())
```

`amount` — строка; разделитель дробной части — точка (`"10.28"`).
`order_id` может содержать только буквы, цифры, подчёркивания и дефисы; эта маска проверяется
SDK локально. Кроме того, Heleket ограничивает длину `order_id` 128 символами.

`theme` принимает `Theme.DARK` или `Theme.LIGHT` и переключает тему оформления платёжной страницы.
`lifetime` задаётся в секундах; Heleket принимает значения от 300 до 43200 (по умолчанию 3600).
Он принимает как элементы `Lifetime`, так и обычные целые числа.

## Получение информации о платеже

Передайте либо `uuid`, либо `order_id`:

```python
payment = await payment_service.payment_info(order_id="order_3331")
# или
payment = await payment_service.payment_info(uuid="<payment_uuid>")
```

Если переданы оба параметра, API идентифицирует инвойс по `order_id`. Если не передан ни один
из них, Pydantic выбросит `ValidationError` локально до отправки запроса. То же правило
действует для `get_aml_links()` и `refund_payment()`.

## Возвраты

```python
result = await payment_service.refund_payment(
    refund_address="<wallet_address>",
    is_subtract=False,
    uuid="<payment_uuid>",
    amount="1",
)
print(result)  # пустой список при успехе
```

`is_subtract=True` — комиссия списывается с баланса мерчанта;
`is_subtract=False` — сумма возврата уменьшается на комиссию. Если переданы и `uuid`, и
`order_id`, приоритет у `uuid`. Запрос возврата подписывается `payout_api_key`.

## История платежей

```python
from datetime import datetime

history = await payment_service.payment_history(
    date_from=datetime(2026, 1, 1),
    date_to=datetime(2026, 12, 31),
)

for item in history.items:
    print(item.uuid, item.order_id, item.payment_status)

print(history.paginate.nextCursor)
```

Чтобы получить следующую страницу, передайте `history.paginate.nextCursor` обратно в `cursor`:

```python
next_page = await payment_service.payment_history(
    date_from=datetime(2026, 1, 1),
    date_to=datetime(2026, 12, 31),
    cursor=history.paginate.nextCursor,
)
```

`cursor` отправляется query-параметром, а `date_from` и `date_to` — в теле запроса.
На последней странице `nextCursor` равен `None`.

Даты отправляются в формате `%Y-%m-%d %H:%M:%S` без часового пояса. Heleket работает
в UTC+3, поэтому передавайте даты в этом часовом поясе.

## Тестовые вебхуки и повторная отправка

`test_webhook()` отправляет тестовый вебхук платежа на `url_callback` и возвращает пустой список:

```python
result = await payment_service.test_webhook(
    url_callback="https://example.com/heleket/webhook",
    currency=CryptoCurrency.USDT,
    network=Network.ETH,
    order_id="order_3331",
)
print(result)  # []
```

`status` по умолчанию равен `PaymentStatus.PAID`. `uuid` и `order_id` необязательны; если не
передать ни один из них, Heleket отправит тестовый вебхук для тестового инвойса.

`resend_webhook()` повторно отправляет вебхук для существующего инвойса. Повторная отправка
доступна только для завершённых инвойсов (`wrong_amount`, `paid` или `paid_over`), созданных
с `url_callback`. Передайте `uuid` или `order_id`; если переданы оба, приоритет у `order_id`:

```python
await payment_service.resend_webhook(order_id="order_3331")
```

Проверка входящих вебхуков описана в разделе [Вебхуки](../webhooks.md).

## Остальные методы

```python
# AML-ссылки на анкету (uuid или order_id)
aml_links = await payment_service.get_aml_links(order_id="order_3331")

# QR-код платёжной страницы (изображение в base64)
qr = await payment_service.generate_qr_code(payment_uuid="<payment_uuid>")

# Доступные платёжные сервисы: валюты, сети, лимиты и комиссии
services = await payment_service.services_info()

# Скидки по валюте и сети
discounts = await payment_service.discount_list()
discount = await payment_service.set_discount(
    currency=CryptoCurrency.USDT,
    network=Network.ETH,
    discount_percent=5,
)
```
