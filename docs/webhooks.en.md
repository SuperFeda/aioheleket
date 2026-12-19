# Webhooks

Heleket sends webhooks when a payment, static wallet payment or payout changes status. A
webhook is a `POST` request with a JSON body and a `sign` field.

`aioheleket` does not register webhook routes for you. Instead, it provides
`WebhookVerifier`, which validates the signature and returns a typed event model.

## Verifying a webhook

Create a verifier from the client and pass the **raw request body** to `verify_raw()`:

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

!!! important "Use the raw body"
    Verify the exact bytes or text received from Heleket. Do not call `request.json()` and then
    re-serialize the payload: the signature is calculated over the original JSON body, including
    its formatting and escaped slashes.

`verify_raw()` accepts `bytes` or `str`. On success it returns one of `PaymentWebhook`,
`WalletWebhook` or `PayoutWebhook`. The verifier removes the `sign` field from the raw JSON
text and computes the signature over the remaining text as-is, so `sign` can be in any
position in the object.

You can also create the verifier directly instead of going through the client:

```python
from aioheleket import WebhookVerifier

verifier = WebhookVerifier(payment_api_key="<payment_api_key>")
```

`WebhookVerifier` is exported from both `aioheleket` and `aioheleket.webhooks`.

## Which key verifies which event

By default, the verifier uses `payment_api_key` for all three event types:
`payment`, `wallet` and `payout`. `HeleketClient.webhook_verifier()` passes only its
`payment_api_key`; `payout_api_key` is not used automatically.

If your account signs some event types with a different key, override them with
`webhook_keys`:

```python
verifier = client.webhook_verifier(
    webhook_keys={
        "payout": "<payout_webhook_key>",
    },
)
```

Supported keys are `payment`, `wallet` and `payout`. Unknown event types and empty keys raise
`ValueError` when the verifier is created. If no key is configured at all,
`WebhookConfigurationError` is raised at construction. If a particular event type has no key
(for example, `payment_api_key` is omitted and only a `payout` override is given), verifying
that event type raises `WebhookConfigurationError`.

## Event models

All events contain the common fields:

| Field | Description |
| --- | --- |
| `type` | `payment`, `wallet` or `payout`. |
| `uuid` | UUID of the payment, wallet payment or payout. |
| `order_id` | Order ID from your system. |
| `amount` | Event amount. |
| `is_final` | Whether the operation is finalized. |
| `status` | Current status. |
| `sign` | Signature received from Heleket. |

Payment and wallet events also expose optional fields such as `payment_amount`,
`payment_amount_usd`, `merchant_amount`, `commission`, `from_`, `wallet_address_uuid`,
`network`, `currency`, `payer_currency`, `additional_data`, `convert` and `txid`.

Payout events expose `merchant_amount`, `commission`, `txid`, `currency`, `network`,
`payer_currency` and `payer_amount`.

When present, `convert` is a `WebhookConvert` with `to_currency`, `rate`, `amount` and an
optional `commission`.

The `from` JSON field is exposed as `from_` because `from` is a Python keyword.

### Successful events

Each event has an `is_successful()` helper:

```python
if isinstance(event, PaymentWebhook) and event.is_successful():
    ...
```

- `PaymentWebhook.is_successful()` returns `True` for `paid` and `paid_over`.
- `WalletWebhook.is_successful()` returns `True` for `paid` and `paid_over`.
- `PayoutWebhook.is_successful()` returns `True` for `paid`.

## Errors

All webhook exceptions live in `aioheleket.exceptions` and inherit from `WebhookError`:

| Exception | Raised when |
| --- | --- |
| `WebhookPayloadError` | The body is not valid UTF-8/JSON, is not a JSON object, has an unknown event type, or does not match the event model. |
| `WebhookSignatureError` | `sign` is missing, empty or does not match the computed signature. |
| `WebhookConfigurationError` | No API key is configured for the event type. |

## Sending test webhooks

The services expose Heleket's test-webhook endpoints:

```python
# Payment test webhook (payment API key)
await payment_service.test_webhook(
    url_callback="https://example.com/heleket/webhook",
    currency="USDT",
    network="ETH",
)

# Resend the webhook for an existing payment
await payment_service.resend_webhook(order_id="order_3331")

# Payout test webhook (signed with the payment API key)
await payout_service.test_webhook(
    url_callback="https://example.com/heleket/webhook",
    currency="USDT",
    network="TRON",
)

# Static wallet test webhook (payment API key; uuid or order_id is required)
await static_wallet_service.test_webhook(
    url_callback="https://example.com/heleket/webhook",
    currency="USDT",
    network="ETH",
    order_id="wal_usdt",
)
```

For payment and payout test webhooks, `uuid` and `order_id` are optional; if neither is
provided, Heleket sends a test webhook for a test invoice or payout. For the static wallet
test webhook, one of `uuid` or `order_id` is required and is validated by Pydantic locally.

`payment_service.resend_webhook()` works only for finalized invoices (`wrong_amount`, `paid` or
`paid_over`) that were created with `url_callback`. Pass either `uuid` or `order_id`; if both are
provided, `order_id` takes precedence.

`PayoutService.test_webhook()` is available on the payout service, but the endpoint itself is
signed with the payment API key. The client therefore needs both `payout_api_key` (to get the
service) and `payment_api_key` (to call `test_webhook()`).

See the [Heleket webhook documentation](https://doc.heleket.hk/methods/payments/webhook) for the
full payload reference.
