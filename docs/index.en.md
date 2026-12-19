# aioheleket

Asynchronous Python library for the [Heleket](https://heleket.com) API.

`aioheleket` is a fully asynchronous, strictly typed client for crypto payments:
invoices, payouts, static wallets, balances, exchange rates and webhook verification.

## Why aioheleket

- **Async first** — built on `asyncio` and `aiohttp`.
- **Typed** — ships with type hints and passes `mypy --strict`.
- **Pydantic models** — requests and responses are immutable Pydantic models.
- **Service-oriented** — one service per Heleket entity.
- **Configurable HTTP layer** — timeouts, connection pool, proxy and headers via `SessionConfig`.

## Installation

=== "pip"

    ```shell
    pip install aioheleket
    ```

=== "uv"

    ```shell
    uv add aioheleket
    ```

## Short example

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

## Other topics

- [Quick start](quick-start.md) — install the library, create a client and send the first request.
- [Sessions](sessions.md) — configure the HTTP layer or implement a custom transport.
- [Webhooks](webhooks.md) — verify incoming webhooks and work with typed event models.
- [Services](services/index.md) — what services exist and which API key each one needs.
- [Heleket API documentation](https://doc.heleket.hk)
- [Examples](https://github.com/SuperFeda/aioheleket/tree/master/examples)
