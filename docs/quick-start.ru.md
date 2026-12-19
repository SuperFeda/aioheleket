# Быстрый старт

Эта страница описывает минимум, необходимый для начала работы с API Heleket.

## Требования

- Python **3.10** или новее.
- `merchant_id` из вашего мерчант-аккаунта Heleket.
- Хотя бы один API-ключ для используемых сервисов: `payment_api_key` или `payout_api_key`.

## Установка

=== "pip"

    ```shell
    pip install aioheleket
    ```

=== "uv"

    ```shell
    uv add aioheleket
    ```

## Создание клиента

```python
from aioheleket import HeleketClient

client = HeleketClient(
    merchant_id="<merchant_id>",
    payment_api_key="<payment_api_key>",
    payout_api_key="<payout_api_key>",
)
```

`merchant_id` обязателен и не может быть пустым; пустое значение приводит к `ValueError`.
API-ключи опциональны — передавайте только те, которые нужны. Каждый геттер сервиса при
вызове проверяет обязательный ключ и выбрасывает `ValueError`, если ключ не передан.

### Какой ключ нужен

| Сервис | Метод клиента | Обязательный ключ |
| --- | --- | --- |
| `PaymentService` | `client.payment_service()` | `payment_api_key` |
| `PayoutService` | `client.payout_service()` | `payout_api_key` |
| `StaticWalletService` | `client.static_wallet_service()` | `payment_api_key` |
| `FinanceService` | `client.finance_service()` | `payment_api_key` |
| `WebhookVerifier` | `client.webhook_verifier(...)` | `payment_api_key` по умолчанию; см. [Вебхуки](webhooks.md) |

Если вы работаете только с выплатами, передайте `payout_api_key` и создавайте только
`payout_service`. Если нужны только инвойсы, достаточно `payment_api_key`.

Два метода используют не тот ключ, что их сервис:

- `PaymentService.refund_payment()` подписывается `payout_api_key`, поэтому для возвратов
  нужны оба ключа: `payment_api_key` (чтобы получить `payment_service()`) и `payout_api_key`.
- `PayoutService.test_webhook()` подписывается `payment_api_key`, поэтому нужны оба ключа:
  `payout_api_key` (чтобы получить `payout_service()`) и `payment_api_key`.

## Первый запрос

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
    )
    print(payment.url, payment.uuid, payment.address)

    await client.close_session()


if __name__ == "__main__":
    asyncio.run(main())
```

Геттеры сервисов **синхронные** — вызывайте `client.payment_service()`, а не
`await client.payment_service()`. Корутинами являются только API-методы. Создание сервиса не
выполняет сетевых запросов: обёртка `AiohttpSession` по умолчанию создаётся лениво, когда
клиенту впервые нужна сессия, а пул соединений `aiohttp.ClientSession` открывается при первом
запросе.

## Закрытие сессии

Всегда закрывайте HTTP-сессию, когда закончили работу:

```python
await client.close_session()
```

Либо используйте клиент как асинхронный контекстный менеджер — он закроет сессию сам:

```python
import asyncio

from aioheleket import HeleketClient


async def main() -> None:
    async with HeleketClient(
        merchant_id="<merchant_id>",
        payment_api_key="<payment_api_key>",
    ) as client:
        payment_service = client.payment_service()
        ...


if __name__ == "__main__":
    asyncio.run(main())
```

И `close_session()`, и контекстный менеджер закрывают только сессию, принадлежащую клиенту.
Внешняя сессия, переданная через `session=`, остаётся открытой, и закрыть её должны вы; для
такого клиента `close_session()` не трогает внешнюю сессию и кэшированные сервисы. После
закрытия собственной сессии клиент можно использовать снова: кэшированные сервисы и request
builder сбрасываются и создаются заново при следующем обращении.

## Настройка HTTP-слоя

Обработка запросов настраивается через `SessionConfig`:

```python
from aioheleket import HeleketClient
from aioheleket.session import SessionConfig

client = HeleketClient(
    merchant_id="<merchant_id>",
    payment_api_key="<payment_api_key>",
    session_config=SessionConfig(
        timeout_s=30.0,
        proxy_url="http://127.0.0.1:8080",
        custom_headers={"X-Request-Source": "my-service"},
    ),
)
```

| Параметр | По умолчанию | Описание |
| --- | --- | --- |
| `timeout_s` | `20.0` | Общий таймаут запроса в секундах. |
| `connector_limit` | `10` | Максимальное число соединений в пуле. |
| `connector_limit_per_host` | `5` | Максимальное число соединений на один хост. |
| `ttl_dns_cache` | `300` | Время жизни DNS-кэша в секундах. |
| `proxy_url` | `None` | Прокси для всех запросов. |
| `verify_ssl` | `True` | Проверять TLS-сертификаты. Отключайте только для локальной отладки. |
| `user_agent` | `aioheleket/<version>` | Заголовок `User-Agent`. |
| `custom_headers` | `{}` | Дополнительные HTTP-заголовки. |

`SessionConfig` — неизменяемая Pydantic-модель с `extra="forbid"`, поэтому неизвестные
параметры приводят к `pydantic.ValidationError`. `timeout_s` должен быть больше нуля, оба
лимита соединений — не меньше `1`, `ttl_dns_cache` — неотрицательным, а
`connector_limit_per_host` не может превышать `connector_limit`.

Можно передать и собственный экземпляр сессии через `session=...`. В этом случае клиент
не владеет ею, и `close_session()` её не закроет. Полное описание жизненного цикла,
справочник по настройкам и пример собственной реализации `BaseSession` см. в разделе
[Сессии](sessions.md).

## Экспорты и перечисления

Пакет верхнего уровня экспортирует `HeleketClient`, `SessionConfig`, `AiohttpSession`,
`WebhookVerifier`, `__version__` и перечисления `CryptoCurrency`, `FiatCurrency`, `Network`,
`CourseSource`, `PaymentStatus`, `AmlLinkStatus`, `PayoutStatus`, `StaticWalletStatus`,
`Priority`, `Lifetime` и `Theme`.

Строковые перечисления сериализуются в обычные строки, а алиасы `*Str` из
`aioheleket.typings.aliases` принимают как элемент перечисления, так и обычную строку,
поэтому аргументы можно передавать как `CryptoCurrency.USDT` или `"USDT"`. `Lifetime` — это
`IntEnum` со значениями времени жизни инвойса в секундах.

## Ошибки

API-исключения находятся в `aioheleket.exceptions` и наследуются от `HeleketAPIError`:

```python
from aioheleket.exceptions import HeleketAPIError

try:
    payment = await payment_service.payment_info(order_id="order_3331")
except HeleketAPIError as exc:
    print(exc.message)
    print(exc.status_code)
    print(exc.method)
```

| Исключение | Когда возникает |
| --- | --- |
| `HeleketAPIError` | Базовый класс; также используется для общих ошибок API и прочих ошибочных ответов (включая не-JSON `4xx`/`5xx`). |
| `InvalidCredentialsError` | API отклонил merchant ID или API-ключ (HTTP `401` с JSON-телом). |
| `HeleketValidationError` | API отклонил запрос и вернул ошибки по полям (`4xx`, кроме `401`, или `state != 0`). |
| `HeleketServerError` | API ответил HTTP `5xx` с JSON-телом. |
| `ClientDecodeError` | Ответ со статусом ниже `400` не удалось декодировать или валидировать, либо такой ответ не является JSON-объектом. |
| `NetworkError` | Запрос не дошёл до сервера (таймаут, ошибка соединения). |

У каждого API-исключения есть `message`, `status_code`, `method`, `json_response` и `errors`.

Исключения проверки вебхуков наследуются от `WebhookError` (`HeleketError`):
`WebhookPayloadError`, `WebhookSignatureError` и `WebhookConfigurationError`. У них есть
`message`. Подробнее см. в разделе [Вебхуки](webhooks.md).

## Полезно знать

- Сервисы кэшируются: повторный вызов `client.payment_service()` вернёт тот же экземпляр.
- Все возвращаемые Pydantic-модели **неизменяемы**; их атрибуты нельзя менять.
- Аргументы запросов валидируются Pydantic до отправки, поэтому неверные значения
  приводят к `pydantic.ValidationError` локально.
- Классы моделей запросов используют `extra="allow"`, поэтому неизвестные поля
  допускаются при их прямом создании. Сигнатуры методов сервисов по-прежнему отклоняют
  неизвестные именованные аргументы через `TypeError`.
- После `close_session()` для собственной сессии клиент можно использовать снова: HTTP-сессия
  создаётся лениво, а геттеры сервисов возвращают новые экземпляры сервисов.
- Входящие вебхуки можно проверять через `client.webhook_verifier()`; см. [Вебхуки](webhooks.md).
