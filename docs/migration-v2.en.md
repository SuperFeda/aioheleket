# Migrating from 1.4.0 to 2.0

`aioheleket` 2.0 is a breaking release. The public API was reorganised around
explicit request models, services became synchronous factories, and the HTTP
layer was rewritten.

!!! warning "Not a drop-in replacement"
    Code written for 1.4.0 will not work with 2.0 without changes. Work through
    the checklist below, then run your test suite.

## Checklist

- [ ] Replace `await client.payment_service()` (and the other three getters) with `client.payment_service()`.
- [ ] Replace `RequestConfig` with `SessionConfig` from `aioheleket.session`.
- [ ] Rename `config=` to `session_config=` in `HeleketClient(...)`.
- [ ] Update imports: `aioheleket.types` → `aioheleket.typings`; request models now live in `aioheleket.services.<service>.methods`, service-specific response models in `aioheleket.services.<service>.types`.
- [ ] Import response models from `aioheleket.services.<service>.types` instead of `aioheleket`.
- [ ] Rename `AMLLinkStatus` → `AmlLinkStatus`.
- [ ] Replace `create_aml_link()` with `get_aml_links()`.
- [ ] Read `QrCodeImage.image` instead of a raw `str`.
- [ ] Handle `BlockWalletResult` / `RefundOnBlockedAddressResult` instead of tuples.
- [ ] Replace `History` with `PaymentHistory` / `PayoutHistory`.
- [ ] Rename exception classes and `validation_errors` → `errors`.
- [ ] Note the key routing of `refund_payment()`, `test_webhook()` and `webhook_verifier()`.
- [ ] Make sure `payout_api_key` is set wherever `refund_payment()` is used.

## 1. Installation

```shell
pip install -U "aioheleket>=2.0"
```

Python **3.10+** is still supported, and the dependencies are unchanged
(`aiohttp`, `pydantic`).

## 2. Module layout

The `aioheleket.types` and `aioheleket.validation` packages no longer exist.
Shared aliases and schemas live under `aioheleket.typings`. Each service owns its
models: request (command) models are in `aioheleket.services.<service>.methods`,
service-specific response models are in `aioheleket.services.<service>.types`.
Shared response schemas such as `Service`, `Pagination` and `QrCodeImage` live in
`aioheleket.typings.schemas`.

| 1.4.0 | 2.0 |
| --- | --- |
| `aioheleket.types.client` | `aioheleket.client` |
| `aioheleket.types.aliases` | `aioheleket.typings.aliases` |
| `aioheleket.types.Currency` | `aioheleket.typings.Currency` |
| `aioheleket.validation.schemas.RequestConfig` | `aioheleket.session.SessionConfig` |
| `aioheleket.validation.schemas.<RequestModel>` | `aioheleket.services.<service>.methods.<RequestModel>` |
| `aioheleket.validation.schemas.<ResponseModel>` | `aioheleket.services.<service>.types.<ResponseModel>` |
| `aioheleket.services.payment_service` | `aioheleket.services.payment.service` |
| `aioheleket.services.payout_service` | `aioheleket.services.payout.service` |
| `aioheleket.services.wallet_service` | `aioheleket.services.static_wallet.service` |
| `aioheleket.services.finance_service` | `aioheleket.services.finance.service` |
| `aioheleket.services.base_service._BaseService` | `aioheleket.services.base_service.BaseService` |
| `aioheleket.request_builder.Response` | removed |
| — | `aioheleket.session.AiohttpSession` / `SessionConfig` |
| — | `aioheleket.webhooks.WebhookVerifier` / `PaymentWebhook` / `WalletWebhook` / `PayoutWebhook` |

The top-level `aioheleket` package exports `HeleketClient`, `SessionConfig`, `AiohttpSession`,
`WebhookVerifier`, `__version__` and the enums. Response models are imported from the service
that produces them:

```python
from aioheleket.services.payment.types import Payment, PaymentHistory
from aioheleket.services.payout.types import Payout
from aioheleket.typings.schemas import Pagination, Service
```

## 3. Client and services

Service getters are now **synchronous**. They validate the API key immediately
and do not perform any network I/O; the default `AiohttpSession` wrapper and its
connection pool are created lazily, and the pool opens on the first request.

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

New constructor parameters in 2.0:

| Parameter | Description |
| --- | --- |
| `session_config` | Replaces `config`; a `SessionConfig` instance. |
| `session` | Optional `BaseSession` implementation. When passed, the client does not own it and `close_session()` will not close it. |
| `api_url` | Overrides the API base URL. |

`HeleketClient` also provides `webhook_verifier(webhook_keys=None)`. It creates a
`WebhookVerifier` using `payment_api_key` by default; see section 13 for details.

## 4. `RequestConfig` → `SessionConfig`

`RequestConfig` was renamed, moved to `aioheleket.session` and extended.

| 1.4.0 `RequestConfig` | 2.0 `SessionConfig` | Notes |
| --- | --- | --- |
| `timeout_s` | `timeout_s` | |
| `max_retries` | — | removed |
| `retry_backoff_s` | — | removed |
| `connector_limit` | `connector_limit` | |
| `connector_limit_per_host` | `connector_limit_per_host` | must not exceed `connector_limit` |
| `ttl_dns_cache` | `ttl_dns_cache` | |
| — | `proxy_url` | new |
| — | `verify_ssl` | new |
| — | `user_agent` | new |
| — | `custom_headers` | new |

!!! warning "Automatic retries were removed"
    In 1.4.0 a request was retried on any error; this feature no longer exists.

## 5. Enums

- All string enums now inherit from `str`, so members compare equal to their
  values (`CryptoCurrency.BTC == "BTC"` is `True`) and serialize to JSON as
  plain strings. `Lifetime` remains an `IntEnum`.
- `AMLLinkStatus` was renamed to `AmlLinkStatus`
  (and `AMLLinkStatusStr` → `AmlLinkStatusStr`).
- `CourseSource.GARANTEXIO` was removed.
- `CryptoCurrency.GRAM` was added.
- `PaymentStatus.CONFIRM_CHECK` and `PaymentStatus.WRONG_AMOUNT_WAITING` were added.
- A new `Theme` enum (`DARK`, `LIGHT`) and `ThemeStr` alias were added; it is
  used by `PaymentService.create_invoice(theme=...)` and is exported from
  `aioheleket`.
- `FiatCurrency` (with the `FiatCurrencyStr` alias) provides fiat currency
  codes, and `Lifetime` provides invoice lifetime values in seconds.

```python
# 1.4.0
from aioheleket import AMLLinkStatus

# 2.0
from aioheleket import AmlLinkStatus
```

## 6. `PaymentService`

| 1.4.0 | 2.0 | Notes |
| --- | --- | --- |
| `test_webhook(...)` | `test_webhook(...)` | available; signed with the payment key |
| `resend_webhook(...)` | `resend_webhook(...)` | available; pass `uuid` or `order_id` |
| `create_invoice(...)` | `create_invoice(...)` | new `theme=` argument; `accuracy_payment_percent` is now `str` (`"0"`), `lifetime` is no longer `Optional` |
| `payment_info(uuid=..., order_id=...)` | same | `uuid` also accepts `uuid.UUID` |
| `create_aml_link(...)` | `get_aml_links(...)` | returns `list[AmlLink]` |
| `generate_qr_code(...)` | same | returns `QrCodeImage` instead of `str` |
| `refund_payment(...)` | same | now signed with the **payout** key |
| `payment_history(...)` | same | returns `PaymentHistory` |
| `services_info()` | same | |
| `discount_list()` | same | |
| `set_discount(...)` | same | |

!!! danger "Refunds need a payout key"
    In 1.4.0 `refund_payment()` was sent with the payment key. In 2.0 it is a
    payout-key method, so `HeleketClient` must receive `payout_api_key`,
    otherwise the call raises `ValueError`.

QR codes now come back as a model:

```python
# 1.4.0
image_base64: str = await payment_service.generate_qr_code(payment.uuid)

# 2.0
qr = await payment_service.generate_qr_code(payment.uuid)
image_base64 = qr.image
```

AML links changed shape as well:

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

| 1.4.0 | 2.0 | Notes |
| --- | --- | --- |
| `test_webhook(...)` | `test_webhook(...)` | available; authenticated with the payment key |
| `create_invoice(...)` | same | `network` is now optional (`None` by default) |
| `calc(...)` | same | |
| `transfer_to_personal_wallet(...)` | same | |
| `transfer_to_business_wallet(...)` | same | |
| `payout_info(...)` | same | `uuid` also accepts `uuid.UUID` |
| `payout_history(...)` | same | returns `PayoutHistory` |
| `services_info()` | same | |

## 8. `StaticWalletService`

| 1.4.0 | 2.0 | Notes |
| --- | --- | --- |
| `test_webhook(...)` | `test_webhook(...)` | available; requires `uuid` or `order_id` |
| `create_wallet(...)` | same | |
| `block_wallet(...)` | same | returns `BlockWalletResult` instead of `tuple[str, str]` |
| `generate_qr_code(...)` | same | returns `QrCodeImage` instead of `str` |
| `blocked_address_refund(...)` | same | returns `RefundOnBlockedAddressResult` instead of `tuple[str, str]` |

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

| 1.4.0 | 2.0 | Notes |
| --- | --- | --- |
| `exchange_rate(from_currency, to_currency=None)` | `exchange_rate(currency)` | the `to_currency` filter was removed |
| `balance()` | same | |

Filter the result on your side when you only need a few pairs:

```python
rates = await finance_service.exchange_rate(CryptoCurrency.BTC)
usdt_rates = [rate for rate in rates if rate.to in {"USDT", "USD"}]
```

## 10. Response models

Models moved out of the top-level package. Two renames are worth calling out:
`AMLLink` → `AmlLink` and `History` → `PaymentHistory` / `PayoutHistory`.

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

Field-level changes:

| Model | 1.4.0 | 2.0 |
| --- | --- | --- |
| `Payout` | `commissions` | `commission` |
| `Payout` | `merchant_amount: Decimal` | `merchant_amount: Optional[Decimal]` |
| `Payment` | `discount_percent: Optional[Decimal]` | `discount_percent: Optional[int]` |
| `Payment` | `payer_currency: str` | `payer_currency: Optional[str]` |
| `CurrencyBalance` | `usd_balance: Decimal` | `usd_balance: Optional[Decimal]` |
| `Discount` | `discount` | `discount` (also accepts the `discount_percent` alias) |
| `PayoutDataInHistory` | — | added `payment_status`, `order_id` |

New models: `QrCodeImage`, `BlockWalletResult`, `RefundOnBlockedAddressResult`.

Shared response schemas (`Service`, `Pagination`, `QrCodeImage`) live in
`aioheleket.typings.schemas`.

## 11. History and pagination

`payment_history()` and `payout_history()` no longer return the shared
`History` model. Each returns its own type with the same `items` + `paginate`
structure.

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

`PayoutHistory` additionally exposes `merchant_uuid`.

!!! note
    Pagination is cursor-based. `payment_history()` and `payout_history()` accept
    an optional `cursor` argument; pass `history.paginate.nextCursor` to fetch
    the next page.

## 12. Errors

| 1.4.0 | 2.0 |
| --- | --- |
| `HeleketError` | `HeleketError` (base class for all errors) |
| `AioheleketError` | `HeleketAPIError` (base class for API errors) |
| `InvalidCredentialsError` | `InvalidCredentialsError` (raised for HTTP `401` with a JSON body) |
| `HeleketServerError` | `HeleketServerError` |
| `HeleketValidationError` | `HeleketValidationError` |
| `NetworkError` | `NetworkError` |
| — | `ClientDecodeError` |
| — | `WebhookError` and subclasses (`WebhookPayloadError`, `WebhookSignatureError`, `WebhookConfigurationError`) |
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

`ClientDecodeError` is new: it is raised when a response cannot be decoded or
validated, or when a response with a status below `400` is a valid JSON value
that is not an object. Error responses keep their status-based exceptions:
`InvalidCredentialsError` is raised for HTTP `401` with a JSON body,
`HeleketServerError` for HTTP `5xx` with a JSON body, and other `4xx` JSON bodies
raise `HeleketAPIError` (or `HeleketValidationError` when field errors are
present). Non-JSON `4xx`/`5xx` bodies raise `HeleketAPIError`. `HeleketAPIError`
subclasses `HeleketError`, and `WebhookError` is the separate base class for
webhook verification errors.

## 13. Webhook testing, resending and verification

`test_webhook()` remains available on `PaymentService`, `PayoutService` and
`StaticWalletService`; `resend_webhook()` remains available on `PaymentService`.
Note the key routing and validation rules:

- `PaymentService.test_webhook()` uses the payment API key and returns `[]`.
- `PayoutService.test_webhook()` is available on the payout service but is
  authenticated with the payment API key, so the client needs both
  `payout_api_key` and `payment_api_key`.
- `StaticWalletService.test_webhook()` uses the payment API key and requires
  either `uuid` or `order_id`; for payment and payout test webhooks those
  arguments are optional.
- `PaymentService.resend_webhook()` resends a webhook for a finalized invoice
  created with `url_callback`. Pass `uuid` or `order_id`; `order_id` takes
  precedence if both are passed.

2.0 adds a verifier for incoming webhooks:

```python
event = client.webhook_verifier().verify_raw(raw_body)
```

By default `WebhookVerifier` verifies `payment`, `wallet` and `payout` events
with `payment_api_key`; `payout_api_key` is not used automatically. Override
per-event keys with `webhook_keys={"payout": payout_key}`. Verification returns
`PaymentWebhook`, `WalletWebhook` or `PayoutWebhook` and raises
`WebhookPayloadError`, `WebhookSignatureError` or `WebhookConfigurationError`.
See [Webhooks](webhooks.md).

## 14. Full example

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

## 15. Behavioural notes

- **Session lifecycle.** `close_session()` closes only a client-owned session and
  clears cached services; an external session passed with `session=` belongs to
  the caller, is not closed and keeps its cached services. The client can be
  reused after closing an owned session.
- **Unknown fields are allowed.** Response models are created with
  `extra="allow"`, so additional API fields are preserved. Request models
  inherit the same configuration, so unknown fields are accepted when you
  construct them directly; service method signatures still reject unknown
  keyword arguments with `TypeError`.
- **Immutable models.** Returned Pydantic models are frozen and cannot be changed.
