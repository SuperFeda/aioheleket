# Вебхуки

Heleket отправляет вебхуки при изменении статуса платежа, пополнения статического кошелька или
выплаты. Вебхук — это `POST`-запрос с JSON-телом и полем `sign`.

`aioheleket` не регистрирует HTTP-маршруты за вас. Вместо этого библиотека предоставляет
`WebhookVerifier`, который проверяет подпись и возвращает типизированную модель события.

## Проверка вебхука

Создайте верификатор через клиент и передайте ему **сырое тело запроса**:

```python
from aiohttp import web

from aioheleket import HeleketClient
from aioheleket.exceptions import WebhookError
from aioheleket.webhooks import PaymentWebhook


client = HeleketClient(
    merchant_id="<merchant_id>",
    payment_api_key="<payment_api_key>",
)


async def handle_webhook(request: web.Request) -> web.Response:
    raw_body = await request.read()

    try:
        event = client.webhook_verifier().verify_raw(raw_body)
    except WebhookError as exc:
        return web.Response(status=400, text=str(exc))

    if isinstance(event, PaymentWebhook):
        print(event.order_id, event.status, event.amount)

    return web.Response(text="ok")
```

!!! important "Используйте сырое тело"
    Проверяйте именно те байты или текст, которые пришли от Heleket. Не вызывайте
    `request.json()` и не сериализуйте payload заново: подпись считается по исходному
    JSON-телу, включая форматирование и экранированные слеши.

`verify_raw()` принимает `bytes` или `str`. При успехе возвращается `PaymentWebhook`,
`WalletWebhook` или `PayoutWebhook`. Верификатор удаляет поле `sign` из исходного JSON-текста
и вычисляет подпись по оставшемуся тексту без изменений, поэтому `sign` может находиться в
объекте на любой позиции.

Верификатор можно создать и напрямую, без клиента:

```python
from aioheleket import WebhookVerifier

verifier = WebhookVerifier(payment_api_key="<payment_api_key>")
```

`WebhookVerifier` экспортируется и из `aioheleket`, и из `aioheleket.webhooks`.

## Каким ключом проверяется событие

По умолчанию верификатор использует `payment_api_key` для всех трёх типов событий:
`payment`, `wallet` и `payout`. `HeleketClient.webhook_verifier()` передаёт только свой
`payment_api_key`; `payout_api_key` автоматически не используется.

Если в вашем аккаунте некоторые события подписываются другим ключом, переопределите их через
`webhook_keys`:

```python
verifier = client.webhook_verifier(
    webhook_keys={
        "payout": "<payout_webhook_key>",
    },
)
```

Поддерживаются ключи `payment`, `wallet` и `payout`. Неизвестный тип события или пустой ключ
приводят к `ValueError` при создании верификатора. Если не настроен ни один ключ,
`WebhookConfigurationError` выбрасывается при создании. Если для конкретного типа события нет
ключа (например, `payment_api_key` не передан и задан только override для `payout`), проверка
этого типа события выбрасывает `WebhookConfigurationError`.

## Модели событий

У всех событий есть общие поля:

| Поле | Описание |
| --- | --- |
| `type` | `payment`, `wallet` или `payout`. |
| `uuid` | UUID платежа, пополнения кошелька или выплаты. |
| `order_id` | Order ID из вашей системы. |
| `amount` | Сумма события. |
| `is_final` | Завершена ли операция. |
| `status` | Текущий статус. |
| `sign` | Подпись, полученная от Heleket. |

События платежа и статического кошелька также содержат необязательные поля
`payment_amount`, `payment_amount_usd`, `merchant_amount`, `commission`, `from_`,
`wallet_address_uuid`, `network`, `currency`, `payer_currency`, `additional_data`, `convert`
и `txid`.

События выплаты содержат `merchant_amount`, `commission`, `txid`, `currency`, `network`,
`payer_currency` и `payer_amount`.

Если поле `convert` присутствует, это `WebhookConvert` с полями `to_currency`, `rate`,
`amount` и необязательным `commission`.

JSON-поле `from` доступно как `from_`, потому что `from` — ключевое слово Python.

### Успешные события

У каждого события есть метод `is_successful()`:

```python
if isinstance(event, PaymentWebhook) and event.is_successful():
    ...
```

- `PaymentWebhook.is_successful()` возвращает `True` для `paid` и `paid_over`.
- `WalletWebhook.is_successful()` возвращает `True` для `paid` и `paid_over`.
- `PayoutWebhook.is_successful()` возвращает `True` для `paid`.

## Ошибки

Все исключения вебхуков находятся в `aioheleket.exceptions` и наследуются от `WebhookError`:

| Исключение | Когда возникает |
| --- | --- |
| `WebhookPayloadError` | Тело не является корректным UTF-8/JSON или JSON-объектом, содержит неизвестный тип события либо не соответствует модели события. |
| `WebhookSignatureError` | Поле `sign` отсутствует, пустое или не совпадает с вычисленной подписью. |
| `WebhookConfigurationError` | Для типа события не настроен API-ключ. |

## Отправка тестовых вебхуков

Сервисы предоставляют методы для тестовых вебхуков Heleket:

```python
# Тестовый вебхук платежа (payment API key)
await payment_service.test_webhook(
    url_callback="https://example.com/heleket/webhook",
    currency="USDT",
    network="ETH",
)

# Повторная отправка вебхука для существующего платежа
await payment_service.resend_webhook(order_id="order_3331")

# Тестовый вебхук выплаты (подписывается payment API key)
await payout_service.test_webhook(
    url_callback="https://example.com/heleket/webhook",
    currency="USDT",
    network="TRON",
)

# Тестовый вебхук статического кошелька (payment API key; нужен uuid или order_id)
await static_wallet_service.test_webhook(
    url_callback="https://example.com/heleket/webhook",
    currency="USDT",
    network="ETH",
    order_id="wal_usdt",
)
```

Для тестовых вебхуков платежа и выплаты `uuid` и `order_id` необязательны; если не передать
ни один из них, Heleket отправит тестовый вебхук для тестового инвойса или выплаты. Для
тестового вебхука статического кошелька нужен `uuid` или `order_id`, и это проверяется
Pydantic локально.

`payment_service.resend_webhook()` работает только для завершённых инвойсов (`wrong_amount`,
`paid` или `paid_over`), созданных с `url_callback`. Передайте `uuid` или `order_id`; если
переданы оба, приоритет у `order_id`.

`PayoutService.test_webhook()` доступен на сервисе выплат, но сам endpoint подписывается
payment-ключом. Поэтому клиенту нужны и `payout_api_key` (чтобы получить сервис), и
`payment_api_key` (чтобы вызвать `test_webhook()`).

Полный справочник по payload см. в
[документации вебхуков Heleket](https://doc.heleket.hk/methods/payments/webhook).
