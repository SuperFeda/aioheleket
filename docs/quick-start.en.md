# Quick start

This page walks you through the minimum needed to start working with the Heleket API.

## Requirements

- Python **3.10** or newer.
- `merchant_id` from your Heleket merchant account.
- At least one API key for the services you use: `payment_api_key` or `payout_api_key`.

## Installation

=== "pip"

    ```shell
    pip install aioheleket
    ```

=== "uv"

    ```shell
    uv add aioheleket
    ```

## Create a client

```python
from aioheleket import HeleketClient

client = HeleketClient(
    merchant_id="<merchant_id>",
    payment_api_key="<payment_api_key>",
    payout_api_key="<payout_api_key>",
)
```

`merchant_id` is required and must not be empty; an empty value raises `ValueError`. API keys
are optional — pass only the ones you need. Each service getter checks its required key when
called and raises `ValueError` if the key was not provided.

### Which key is required

| Service | Client method | Required key |
| --- | --- | --- |
| `PaymentService` | `client.payment_service()` | `payment_api_key` |
| `PayoutService` | `client.payout_service()` | `payout_api_key` |
| `StaticWalletService` | `client.static_wallet_service()` | `payment_api_key` |
| `FinanceService` | `client.finance_service()` | `payment_api_key` |
| `WebhookVerifier` | `client.webhook_verifier(...)` | `payment_api_key` by default; see [Webhooks](webhooks.md) |

If you only work with payouts, pass `payout_api_key` and create only `payout_service`.
If you only create invoices, `payment_api_key` is enough.

Two methods use a different key than their service getter:

- `PaymentService.refund_payment()` is authenticated with `payout_api_key`, so issuing refunds
  requires both `payment_api_key` (to obtain `payment_service()`) and `payout_api_key`.
- `PayoutService.test_webhook()` is authenticated with `payment_api_key`, so it requires both
  `payout_api_key` (to obtain `payout_service()`) and `payment_api_key`.

## The first request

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

Service getters are **synchronous** — call `client.payment_service()`, not `await client.payment_service()`.
Only the API methods themselves are coroutines. Creating a service performs no network I/O:
the default `AiohttpSession` wrapper is created lazily when the client first needs a session,
and its `aiohttp.ClientSession` connection pool opens on the first request.

## Closing the session

Always close the HTTP session when you are done:

```python
await client.close_session()
```

Or use the client as an asynchronous context manager — it closes the session automatically:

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

Both `close_session()` and the context manager close only the session owned by the client. An
external session passed with `session=` stays open and must be closed by you; for such a client
`close_session()` leaves the external session and cached services as they are. After closing an
owned session, the client can be reused: cached services and the request builder are reset and
recreated on the next access.

## Configuring the HTTP layer

Request handling is configured with `SessionConfig`:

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

| Option | Default | Description |
| --- | --- | --- |
| `timeout_s` | `20.0` | Total request timeout, in seconds. |
| `connector_limit` | `10` | Maximum number of connections in the pool. |
| `connector_limit_per_host` | `5` | Maximum number of connections per host. |
| `ttl_dns_cache` | `300` | DNS cache TTL, in seconds. |
| `proxy_url` | `None` | Proxy URL used for all requests. |
| `verify_ssl` | `True` | Verify TLS certificates. Disable only for local debugging. |
| `user_agent` | `aioheleket/<version>` | `User-Agent` header. |
| `custom_headers` | `{}` | Additional HTTP headers. |

`SessionConfig` is a frozen Pydantic model with `extra="forbid"`, so unknown options raise
`pydantic.ValidationError`. `timeout_s` must be greater than zero, both connector limits must be
at least `1`, `ttl_dns_cache` must be non-negative, and `connector_limit_per_host` cannot exceed
`connector_limit`.

You can also pass your own session instance with `session=...`. In that case the client
does not own it and `close_session()` will not close it. See [Sessions](sessions.md) for the
full session lifecycle, configuration reference and a custom `BaseSession` implementation.

## Exports and enums

The top-level package exports `HeleketClient`, `SessionConfig`, `AiohttpSession`,
`WebhookVerifier`, `__version__` and the enums `CryptoCurrency`, `FiatCurrency`, `Network`,
`CourseSource`, `PaymentStatus`, `AmlLinkStatus`, `PayoutStatus`, `StaticWalletStatus`,
`Priority`, `Lifetime` and `Theme`.

String enums serialize to their plain string values, and the `*Str` aliases in
`aioheleket.typings.aliases` accept either an enum member or a plain string, so arguments can
be passed as `CryptoCurrency.USDT` or `"USDT"`. `Lifetime` is an `IntEnum` of invoice lifetime
values in seconds.

## Errors

API exceptions live in `aioheleket.exceptions` and inherit from `HeleketAPIError`:

```python
from aioheleket.exceptions import HeleketAPIError

try:
    payment = await payment_service.payment_info(order_id="order_3331")
except HeleketAPIError as exc:
    print(exc.message)
    print(exc.status_code)
    print(exc.method)
```

| Exception | Raised when |
| --- | --- |
| `HeleketAPIError` | Base class; also used for generic API errors and other error responses (including non-JSON `4xx`/`5xx`). |
| `InvalidCredentialsError` | The API rejected the merchant ID or API key (HTTP `401` with a JSON body). |
| `HeleketValidationError` | The API rejected the request and returned field errors (`4xx` other than `401`, or `state != 0`). |
| `HeleketServerError` | The API responded with HTTP `5xx` and a JSON body. |
| `ClientDecodeError` | A response with a status below `400` could not be decoded or validated, or was not a JSON object. |
| `NetworkError` | The request failed before reaching the server (timeout, connection error). |

Every API exception exposes `message`, `status_code`, `method`, `json_response` and `errors`.

Webhook verification errors inherit from `WebhookError` (`HeleketError`) instead:
`WebhookPayloadError`, `WebhookSignatureError` and `WebhookConfigurationError`. They expose
`message`. See [Webhooks](webhooks.md).

## Good to know

- Services are cached: repeated calls to `client.payment_service()` return the same instance.
- All returned Pydantic models are **immutable**; their attributes cannot be changed.
- Request arguments are validated by Pydantic before anything is sent, so invalid values raise
  a `pydantic.ValidationError` locally.
- Request model classes use `extra="allow"`, so unknown fields are accepted when you construct
  them directly. Service method signatures still reject unknown keyword arguments with
  `TypeError`.
- After `close_session()` on an owned session, the client can still be reused: a new HTTP session
  is created lazily and service getters return fresh service instances.
- Incoming webhooks can be verified with `client.webhook_verifier()`; see [Webhooks](webhooks.md).
