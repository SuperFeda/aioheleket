# Миграция с 1.4.0 на 2.0

`aioheleket` 2.0 — ломающий релиз. Публичный API перестроен вокруг явных
моделей запросов, сервисы стали синхронными фабриками, а HTTP-слой переписан.

!!! warning "Это не замена «один в один»"
    Код, написанный для 1.4.0, не заработает с 2.0 без изменений. Пройдите
    чек-лист ниже, а затем прогоните свои тесты.

## Чек-лист

- [ ] Замените `await client.payment_service()` (и остальные три геттера) на `client.payment_service()`.
- [ ] Замените `RequestConfig` на `SessionConfig` из `aioheleket.session`.
- [ ] Переименуйте `config=` в `session_config=` в `HeleketClient(...)`.
- [ ] Обновите импорты: `aioheleket.types` → `aioheleket.typings`; модели запросов теперь в `aioheleket.services.<сервис>.methods`, модели ответов конкретного сервиса — в `aioheleket.services.<сервис>.types`.
- [ ] Импортируйте модели ответов из `aioheleket.services.<сервис>.types`, а не из `aioheleket`.
- [ ] Переименуйте `AMLLinkStatus` → `AmlLinkStatus`.
- [ ] Замените `create_aml_link()` на `get_aml_links()`.
- [ ] Читайте `QrCodeImage.image` вместо «сырой» строки.
- [ ] Обрабатывайте `BlockWalletResult` / `RefundOnBlockedAddressResult` вместо кортежей.
- [ ] Замените `History` на `PaymentHistory` / `PayoutHistory`.
- [ ] Переименуйте классы исключений, а `validation_errors` → `errors`.
- [ ] Учтите маршрутизацию ключей для `refund_payment()`, `test_webhook()` и `webhook_verifier()`.
- [ ] Убедитесь, что там, где вызывается `refund_payment()`, задан `payout_api_key`.

## 1. Установка

```shell
pip install -U "aioheleket>=2.0"
```

Поддерживается Python **3.10+**, зависимости не изменились
(`aiohttp`, `pydantic`).

## 2. Структура модулей

Пакетов `aioheleket.types` и `aioheleket.validation` больше нет. Общие алиасы
и схемы находятся в `aioheleket.typings`. Модели принадлежат конкретному
сервису: модели запросов (командные объекты) — в
`aioheleket.services.<сервис>.methods`, модели ответов конкретного сервиса — в
`aioheleket.services.<сервис>.types`. Общие схемы ответов (`Service`,
`Pagination`, `QrCodeImage`) находятся в `aioheleket.typings.schemas`.

| 1.4.0 | 2.0 |
| --- | --- |
| `aioheleket.types.client` | `aioheleket.client` |
| `aioheleket.types.aliases` | `aioheleket.typings.aliases` |
| `aioheleket.types.Currency` | `aioheleket.typings.Currency` |
| `aioheleket.validation.schemas.RequestConfig` | `aioheleket.session.SessionConfig` |
| `aioheleket.validation.schemas.<RequestModel>` | `aioheleket.services.<сервис>.methods.<RequestModel>` |
| `aioheleket.validation.schemas.<ResponseModel>` | `aioheleket.services.<сервис>.types.<ResponseModel>` |
| `aioheleket.services.payment_service` | `aioheleket.services.payment.service` |
| `aioheleket.services.payout_service` | `aioheleket.services.payout.service` |
| `aioheleket.services.wallet_service` | `aioheleket.services.static_wallet.service` |
| `aioheleket.services.finance_service` | `aioheleket.services.finance.service` |
| `aioheleket.services.base_service._BaseService` | `aioheleket.services.base_service.BaseService` |
| `aioheleket.request_builder.Response` | удалён |
| — | `aioheleket.session.AiohttpSession` / `SessionConfig` |
| — | `aioheleket.webhooks.WebhookVerifier` / `PaymentWebhook` / `WalletWebhook` / `PayoutWebhook` |

Пакет `aioheleket` верхнего уровня экспортирует `HeleketClient`, `SessionConfig`,
`AiohttpSession`, `WebhookVerifier`, `__version__` и перечисления. Модели ответов
импортируются из сервиса, который их возвращает:

```python
from aioheleket.services.payment.types import Payment, PaymentHistory
from aioheleket.services.payout.types import Payout
from aioheleket.typings.schemas import Pagination, Service
```

## 3. Клиент и сервисы

Геттеры сервисов теперь **синхронные**. Они сразу проверяют API-ключ и не
выполняют сетевых запросов; обёртка `AiohttpSession` по умолчанию и её пул
соединений создаются лениво, а пул открывается при первом запросе.

=== "1.4.0"

    ```python
    from aioheleket import HeleketClient, RequestConfig

    client = HeleketClient(
        merchant_id="<merchant_id>",
        payment_api_key="<payment_api_key>",
        payout_api_key="<payout_api_key>",
        config=RequestConfig(timeout_s=30.0),
    )

    payment_service = await client.payment_service()
    payout_service = await client.payout_service()
    ```

=== "2.0"

    ```python
    from aioheleket import HeleketClient
    from aioheleket.session import SessionConfig

    client = HeleketClient(
        merchant_id="<merchant_id>",
        payment_api_key="<payment_api_key>",
        payout_api_key="<payout_api_key>",
        session_config=SessionConfig(timeout_s=30.0),
    )

    payment_service = client.payment_service()
    payout_service = client.payout_service()
    ```

Новые параметры конструктора в 2.0:

| Параметр | Описание |
| --- | --- |
| `session_config` | Заменяет `config`; экземпляр `SessionConfig`. |
| `session` | Необязательная реализация `BaseSession`. Если передана, клиент ей не владеет и `close_session()` её не закроет. |
| `api_url` | Переопределяет базовый URL API. |

В v2.0 у `HeleketClient` появился метод `webhook_verifier(webhook_keys=None)` для верификации вебхуков. Он создаёт
`WebhookVerifier`, по умолчанию используя `payment_api_key`; подробности см. в разделе 13.

## 4. `RequestConfig` → `SessionConfig`

`RequestConfig` переименован, переехал в `aioheleket.session` и расширен.

| 1.4.0 `RequestConfig` | 2.0 `SessionConfig` | Примечание |
| --- | --- | --- |
| `timeout_s` | `timeout_s` | |
| `max_retries` | — | удалено |
| `retry_backoff_s` | — | удалено |
| `connector_limit` | `connector_limit` | |
| `connector_limit_per_host` | `connector_limit_per_host` | не может превышать `connector_limit` |
| `ttl_dns_cache` | `ttl_dns_cache` | |
| — | `proxy_url` | новое |
| — | `verify_ssl` | новое |
| — | `user_agent` | новое |
| — | `custom_headers` | новое |

!!! warning "Автоматические ретраи убраны"
    В 1.4.0 запрос отправлялся повторно в случае какой-либо ошибки, сейчас этой функции нет.

## 5. Перечисления

- Все строковые перечисления теперь наследуются от `str`, поэтому элементы
  равны своим значениям (`CryptoCurrency.BTC == "BTC"` — это `True`) и
  сериализуются в JSON как обычные строки. `Lifetime` остаётся `IntEnum`.
- `AMLLinkStatus` переименован в `AmlLinkStatus`
  (и `AMLLinkStatusStr` → `AmlLinkStatusStr`).
- `CourseSource.GARANTEXIO` удалён.
- Добавлен `CryptoCurrency.GRAM`.
- Добавлены `PaymentStatus.CONFIRM_CHECK` и `PaymentStatus.WRONG_AMOUNT_WAITING`.
- Добавлены перечисление `Theme` (`DARK`, `LIGHT`) и алиас `ThemeStr`; оно
  используется в `PaymentService.create_invoice(theme=...)` и экспортируется
  из `aioheleket`.
- `FiatCurrency` (с алиасом `FiatCurrencyStr`) содержит коды фиатных валют, а
  `Lifetime` — значения времени жизни инвойса в секундах.

```python
# 1.4.0
from aioheleket import AMLLinkStatus

# 2.0
from aioheleket import AmlLinkStatus
```

## 6. `PaymentService`

| 1.4.0 | 2.0 | Примечание |
| --- | --- | --- |
| `test_webhook(...)` | `test_webhook(...)` | доступен; подписывается payment-ключом |
| `resend_webhook(...)` | `resend_webhook(...)` | доступен; передайте `uuid` или `order_id` |
| `create_invoice(...)` | `create_invoice(...)` | новый аргумент `theme=`; `accuracy_payment_percent` теперь `str` (`"0"`), `lifetime` больше не `Optional` |
| `payment_info(uuid=..., order_id=...)` | без изменений | `uuid` принимает и `uuid.UUID` |
| `create_aml_link(...)` | `get_aml_links(...)` | возвращает `list[AmlLink]` |
| `generate_qr_code(...)` | без изменений | возвращает `QrCodeImage` вместо `str` |
| `refund_payment(...)` | без изменений | теперь подписывается **payout**-ключом |
| `payment_history(...)` | без изменений | возвращает `PaymentHistory` |
| `services_info()` | без изменений | |
| `discount_list()` | без изменений | |
| `set_discount(...)` | без изменений | |

!!! danger "Для возвратов нужен payout-ключ"
    В 1.4.0 `refund_payment()` отправлялся с payment-ключом. В 2.0 это метод
    payout-ключа, поэтому `HeleketClient` должен получить `payout_api_key`,
    иначе вызов выбросит `ValueError`.

QR-коды теперь возвращаются моделью:

```python
# 1.4.0
image_base64: str = await payment_service.generate_qr_code(payment.uuid)

# 2.0
qr = await payment_service.generate_qr_code(payment.uuid)
image_base64 = qr.image
```

AML-ссылки тоже изменились:

```python
# 1.4.0
aml_link = await payment_service.create_aml_link(order_id="order_1")
print(aml_link.link)

# 2.0
aml_links = await payment_service.get_aml_links(order_id="order_1")
for aml_link in aml_links:
    print(aml_link.link, aml_link.status)
```

## 7. `PayoutService`

| 1.4.0 | 2.0 | Примечание |
| --- | --- | --- |
| `test_webhook(...)` | `test_webhook(...)` | доступен; авторизуется payment-ключом |
| `create_invoice(...)` | без изменений | `network` теперь необязателен (`None` по умолчанию) |
| `calc(...)` | без изменений | |
| `transfer_to_personal_wallet(...)` | без изменений | |
| `transfer_to_business_wallet(...)` | без изменений | |
| `payout_info(...)` | без изменений | `uuid` принимает и `uuid.UUID` |
| `payout_history(...)` | без изменений | возвращает `PayoutHistory` |
| `services_info()` | без изменений | |

## 8. `StaticWalletService`

| 1.4.0 | 2.0 | Примечание |
| --- | --- | --- |
| `test_webhook(...)` | `test_webhook(...)` | доступен; требует `uuid` или `order_id` |
| `create_wallet(...)` | без изменений | |
| `block_wallet(...)` | без изменений | возвращает `BlockWalletResult` вместо `tuple[str, str]` |
| `generate_qr_code(...)` | без изменений | возвращает `QrCodeImage` вместо `str` |
| `blocked_address_refund(...)` | без изменений | возвращает `RefundOnBlockedAddressResult` вместо `tuple[str, str]` |

```python
# 1.4.0
wallet_uuid, status = await static_wallet_service.block_wallet(order_id="wal_1")
commission, amount = await static_wallet_service.blocked_address_refund(
    refund_address="<address>", order_id="wal_1"
)

# 2.0
blocked = await static_wallet_service.block_wallet(order_id="wal_1")
print(blocked.uuid, blocked.status)

refund = await static_wallet_service.blocked_address_refund(
    refund_address="<address>", order_id="wal_1"
)
print(refund.commission, refund.amount)
```

## 9. `FinanceService`

| 1.4.0 | 2.0 | Примечание |
| --- | --- | --- |
| `exchange_rate(from_currency, to_currency=None)` | `exchange_rate(currency)` | фильтр `to_currency` удалён |
| `balance()` | без изменений | |

Отфильтруйте результат сами, если нужны только отдельные пары:

```python
rates = await finance_service.exchange_rate(CryptoCurrency.BTC)
usdt_rates = [rate for rate in rates if rate.to in {"USDT", "USD"}]
```

## 10. Модели ответов

Модели больше не экспортируются из корня пакета. Отдельно стоит отметить два
переименования: `AMLLink` → `AmlLink` и `History` → `PaymentHistory` / `PayoutHistory`.

| 1.4.0 | 2.0 |
| --- | --- |
| `aioheleket.Payment` | `aioheleket.services.payment.types.Payment` |
| `aioheleket.Payout` | `aioheleket.services.payout.types.Payout` |
| `aioheleket.StaticWallet` | `aioheleket.services.static_wallet.types.StaticWallet` |
| `aioheleket.Balance` | `aioheleket.services.finance.types.Balance` |
| `aioheleket.Course` | `aioheleket.services.finance.types.Course` |
| `aioheleket.Discount` | `aioheleket.services.payment.types.Discount` |
| `aioheleket.AMLLink` | `aioheleket.services.payment.types.AmlLink` |
| `aioheleket.History` | `aioheleket.services.payment.types.PaymentHistory` / `aioheleket.services.payout.types.PayoutHistory` |
| `aioheleket.Transfer` | `aioheleket.services.payout.types.Transfer` |
| `aioheleket.PayoutWithdrawalAmount` | `aioheleket.services.payout.types.PayoutWithdrawalAmount` |
| `aioheleket.Service` | `aioheleket.typings.schemas.Service` |

Изменения на уровне полей:

| Модель | 1.4.0 | 2.0 |
| --- | --- | --- |
| `Payout` | `commissions` | `commission` |
| `Payout` | `merchant_amount: Decimal` | `merchant_amount: Optional[Decimal]` |
| `Payment` | `discount_percent: Optional[Decimal]` | `discount_percent: Optional[int]` |
| `Payment` | `payer_currency: str` | `payer_currency: Optional[str]` |
| `CurrencyBalance` | `usd_balance: Decimal` | `usd_balance: Optional[Decimal]` |
| `Discount` | `discount` | `discount` (принимает и алиас `discount_percent`) |
| `PayoutDataInHistory` | — | добавлены `payment_status`, `order_id` |

Новые модели: `QrCodeImage`, `BlockWalletResult`, `RefundOnBlockedAddressResult`.

Общие схемы ответов (`Service`, `Pagination`, `QrCodeImage`) находятся в
`aioheleket.typings.schemas`.

## 11. История и пагинация

`payment_history()` и `payout_history()` больше не возвращают общую модель
`History`. Каждый метод возвращает свой тип с той же структурой `items` + `paginate`.

```python
history = await payment_service.payment_history(
    date_from=datetime(2026, 1, 1),
    date_to=datetime(2026, 12, 31),
)

for item in history.items:
    print(item.uuid, item.payment_status)

print(history.paginate.nextCursor)

next_page = await payment_service.payment_history(
    date_from=datetime(2026, 1, 1),
    date_to=datetime(2026, 12, 31),
    cursor=history.paginate.nextCursor,
)
```

У `PayoutHistory` дополнительно есть `merchant_uuid`.

!!! note
    Пагинация основана на курсорах. `payment_history()` и `payout_history()`
    принимают необязательный аргумент `cursor`; передайте
    `history.paginate.nextCursor`, чтобы получить следующую страницу.

## 12. Ошибки

| 1.4.0 | 2.0 |
| --- | --- |
| `HeleketError` | `HeleketError` (базовый класс для всех ошибок) |
| `AioheleketError` | `HeleketAPIError` (базовый класс для ошибок API) |
| `InvalidCredentialsError` | `InvalidCredentialsError` (выбрасывается при HTTP `401` с JSON-телом) |
| `HeleketServerError` | `HeleketServerError` |
| `HeleketValidationError` | `HeleketValidationError` |
| `NetworkError` | `NetworkError` |
| — | `ClientDecodeError` |
| — | `WebhookError` и наследники (`WebhookPayloadError`, `WebhookSignatureError`, `WebhookConfigurationError`) |
| `validation_errors` | `errors` |
| `NetworkError.exc` | — |

```python
# 1.4.0
from aioheleket.exceptions import HeleketError

try:
    ...
except HeleketError as exc:
    print(exc.validation_errors)

# 2.0
from aioheleket.exceptions import HeleketAPIError

try:
    ...
except HeleketAPIError as exc:
    print(exc.message, exc.status_code, exc.method, exc.errors)
```

`ClientDecodeError` — новое исключение: оно выбрасывается, когда ответ не
удаётся декодировать или валидировать, либо когда ответ со статусом ниже `400`
является валидным JSON, но не объектом. Для ошибочных ответов сохраняются
исключения по статусу: `InvalidCredentialsError` выбрасывается при HTTP `401` с
JSON-телом, `HeleketServerError` — при HTTP `5xx` с JSON-телом, а остальные
`4xx` с JSON-телом приводят к `HeleketAPIError` (или `HeleketValidationError`,
если в теле есть ошибки полей). Не-JSON ответы `4xx`/`5xx` приводят к
`HeleketAPIError`. `HeleketAPIError` наследуется от `HeleketError`, а
`WebhookError` — отдельный базовый класс для ошибок проверки вебхуков.

## 13. Тестовые вебхуки, повторная отправка и проверка

`test_webhook()` остаётся доступным в `PaymentService`, `PayoutService` и
`StaticWalletService`; `resend_webhook()` — в `PaymentService`. Обратите внимание
на маршрутизацию ключей и правила валидации:

- `PaymentService.test_webhook()` использует payment-ключ и возвращает `[]`.
- `PayoutService.test_webhook()` доступен в сервисе выплат, но авторизуется
  payment-ключом, поэтому клиенту нужны и `payout_api_key`, и `payment_api_key`.
- `StaticWalletService.test_webhook()` использует payment-ключ и требует
  `uuid` или `order_id`; для тестовых вебхуков платежа и выплаты эти аргументы
  необязательны.
- `PaymentService.resend_webhook()` повторно отправляет вебхук для завершённого
  инвойса, созданного с `url_callback`. Передайте `uuid` или `order_id`; если
  переданы оба, приоритет у `order_id`.

В 2.0 добавлен верификатор входящих вебхуков:

```python
event = client.webhook_verifier().verify_raw(raw_body)
```

По умолчанию `WebhookVerifier` проверяет события `payment`, `wallet` и `payout`
с помощью `payment_api_key`; `payout_api_key` автоматически не используется.
Переопределите ключи для отдельных типов через
`webhook_keys={"payout": payout_key}`. Проверка возвращает `PaymentWebhook`,
`WalletWebhook` или `PayoutWebhook` и выбрасывает `WebhookPayloadError`,
`WebhookSignatureError` или `WebhookConfigurationError`. Подробнее см. в разделе
[Вебхуки](webhooks.md).

## 14. Полный пример

=== "1.4.0"

    ```python
    import asyncio
    from datetime import datetime

    from aioheleket import CryptoCurrency, HeleketClient, Network, RequestConfig


    async def main() -> None:
        client = HeleketClient(
            merchant_id="<merchant_id>",
            payment_api_key="<payment_api_key>",
            payout_api_key="<payout_api_key>",
            config=RequestConfig(timeout_s=30.0),
        )
        payment_service = await client.payment_service()

        payment = await payment_service.create_invoice(
            amount="10",
            currency=CryptoCurrency.USDT,
            network=Network.TRON,
            order_id="order_1",
        )

        image_base64 = await payment_service.generate_qr_code(payment.uuid)

        history = await payment_service.payment_history(
            date_from=datetime(2026, 1, 1),
        )
        for item in history.items:
            print(item.uuid, item.payment_status)

        await client.close_session()


    if __name__ == "__main__":
        asyncio.run(main())
    ```

=== "2.0"

    ```python
    import asyncio
    from datetime import datetime

    from aioheleket import CryptoCurrency, HeleketClient, Network
    from aioheleket.session import SessionConfig


    async def main() -> None:
        async with HeleketClient(
            merchant_id="<merchant_id>",
            payment_api_key="<payment_api_key>",
            payout_api_key="<payout_api_key>",
            session_config=SessionConfig(timeout_s=30.0),
        ) as client:
            payment_service = client.payment_service()

            payment = await payment_service.create_invoice(
                amount="10",
                currency=CryptoCurrency.USDT,
                network=Network.TRON,
                order_id="order_1",
            )

            qr = await payment_service.generate_qr_code(payment.uuid)
            image_base64 = qr.image

            history = await payment_service.payment_history(
                date_from=datetime(2026, 1, 1),
            )
            for item in history.items:
                print(item.uuid, item.payment_status)


    if __name__ == "__main__":
        asyncio.run(main())
    ```

## 15. Особенности поведения

- **Жизненный цикл сессии.** `close_session()` закрывает только сессию,
  принадлежащую клиенту, и сбрасывает кэшированные сервисы; внешняя сессия,
  переданная через `session=`, принадлежит вызывающему коду, не закрывается и
  сохраняет кэшированные сервисы. После закрытия собственной сессии клиент можно
  использовать снова.
- **Неизвестные поля разрешены.** Модели ответов создаются с
  `extra="allow"`, поэтому дополнительные поля API сохраняются. Модели
  запросов наследуют ту же настройку, поэтому неизвестные поля принимаются
  при их прямом создании; сигнатуры методов сервисов по-прежнему отклоняют
  неизвестные именованные аргументы через `TypeError`.
- **Неизменяемые модели.** Возвращаемые Pydantic-модели заморожены и не изменяются.
