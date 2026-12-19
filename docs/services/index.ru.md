# Сервисы

Сервис — это тонкая асинхронная обёртка над одной сущностью Heleket. Каждый сервис
группирует API-методы этой сущности и возвращает типизированные Pydantic-модели.

## Получение сервиса

Сервисы создаются из клиента:

```python
from aioheleket import HeleketClient

client = HeleketClient(
    merchant_id="<merchant_id>",
    payment_api_key="<payment_api_key>",
    payout_api_key="<payout_api_key>",
)

payment_service = client.payment_service()
payout_service = client.payout_service()
```

Геттеры сервисов синхронные. Они не выполняют сетевых вызовов: обёртка `AiohttpSession` по
умолчанию создаётся лениво, когда клиенту впервые нужна сессия, а пул соединений
`aiohttp.ClientSession` открывается при первом запросе.

## Доступные сервисы

| Сервис | Геттер | Обязательный ключ | За что отвечает |
| --- | --- | --- | --- |
| [`PaymentService`](payment.md) | `client.payment_service()` | `payment_api_key` | Инвойсы, возвраты, AML-ссылки, QR-коды, история платежей, скидки. |
| [`PayoutService`](payout.md) | `client.payout_service()` | `payout_api_key` | Выплаты, расчёт суммы вывода, переводы, история выплат. |
| [`StaticWalletService`](static-wallet.md) | `client.static_wallet_service()` | `payment_api_key` | Статические кошельки, блокировка, QR-коды, возврат с заблокированных адресов. |
| [`FinanceService`](finance.md) | `client.finance_service()` | `payment_api_key` | Балансы и обменные курсы. |

Смешанная маршрутизация ключей: `PaymentService.refund_payment()` подписывается
`payout_api_key`, а `PayoutService.test_webhook()` — `payment_api_key`.

## Модели

Модели ответов конкретного сервиса находятся в `aioheleket.services.<сервис>.types`,
а модели запросов (командные объекты, которые сервисы собирают внутри) — в
`aioheleket.services.<сервис>.methods`. Общие схемы ответов, такие как `Service`,
`Pagination` и `QrCodeImage`, находятся в `aioheleket.typings.schemas`.

Все модели наследуются от `AioheleketObject`: они неизменяемые (`frozen=True`), принимают
неизвестные поля (`extra="allow"`) и хранят значения перечислений как обычные строки
(`use_enum_values=True`).

```python
from aioheleket.services.payment.types import Payment, PaymentHistory
from aioheleket.services.payout.types import Payout
```

## Общие правила

- **Один экземпляр на клиент.** Повторный вызов одного и того же геттера возвращает тот же
  объект сервиса, пока закрытие собственной сессии через `close_session()` не сбросит кэш
  сервисов клиента.
- **Ключи проверяются геттерами.** Если нужный ключ не был передан клиенту, вызов геттера
  сразу выбрасывает `ValueError`.
- **Методы — корутины.** Вызывайте их через `await`, например
  `await payment_service.create_invoice(...)`.
- **Ответы неизменяемы.** Возвращаемые Pydantic-модели заморожены и не изменяются; методы,
  возвращающие коллекции, возвращают списки.
- **Входные данные валидируются.** Аргументы методов проверяются Pydantic до отправки запроса.
- **Сервисы можно совмещать.** Один клиент может обслуживать платежи, выплаты, кошельки и
  финансы одновременно, если переданы соответствующие ключи.
