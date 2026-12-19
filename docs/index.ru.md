# aioheleket

Асинхронная Python-библиотека для API криптоплатежей [Heleket](https://heleket.com).

`aioheleket` — полностью асинхронный, строго типизированный клиент для криптоплатежей:
инвойсы, выплаты, статические кошельки, балансы, обменные курсы и проверка вебхуков.

## Почему aioheleket

- **Async first** — построена на `asyncio` и `aiohttp`.
- **Типизация** — поставляется с type hints и проходит `mypy --strict`.
- **Pydantic-модели** — запросы и ответы представлены неизменяемыми Pydantic-моделями.
- **Сервисная архитектура** — отдельный сервис для каждой сущности Heleket.
- **Настраиваемый HTTP-слой** — таймауты, пул соединений, прокси и заголовки через `SessionConfig`.

## Установка

=== "pip"

    ```shell
    pip install aioheleket
    ```

=== "uv"

    ```shell
    uv add aioheleket
    ```

## Короткий пример

```python
import asyncio

from aioheleket import HeleketClient


async def main() -> None:
    client = HeleketClient(
        merchant_id="<merchant_id>",
        payment_api_key="<payment_api_key>",
    )
    payment_service = client.payment_service()

    payment = await payment_service.create_invoice(
        amount="2",
        currency="USDT",
        network="ETH",
        order_id="order_3331",
        lifetime=2000,
    )
    print(payment.url)

    await client.close_session()


if __name__ == "__main__":
    asyncio.run(main())
```

## Другие темы

- [Быстрый старт](quick-start.md) — установка, создание клиента и первый запрос.
- [Сессии](sessions.md) — настройка HTTP-слоя и собственная реализация транспорта.
- [Вебхуки](webhooks.md) — проверка входящих вебхуков и работа с типизированными событиями.
- [Сервисы](services/index.md) — какие сервисы есть и какой ключ нужен каждому.
- [Документация Heleket API](https://doc.heleket.hk)
- [Примеры](https://github.com/SuperFeda/aioheleket/tree/master/examples)
