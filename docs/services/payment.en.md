# PaymentService

`PaymentService` works with invoices (payments): creating invoices, checking their status,
refunds, AML links, QR codes, payment history and discounts.

## Requirements

- `payment_api_key` passed to `HeleketClient`.

!!! note
    `refund_payment()` is sent with the payout key, so the client also needs `payout_api_key`
    if you plan to issue refunds.

## Getting the service

```python
from aioheleket import HeleketClient

client = HeleketClient(
    merchant_id="<merchant_id>",
    payment_api_key="<payment_api_key>",
)
payment_service = client.payment_service()
```

## Methods

| aioheleket method | HeleketAPI method |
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

## Creating an invoice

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

`amount` is a string; use a dot as the decimal separator (`"10.28"`).
`order_id` may contain only letters, digits, underscores and dashes; the SDK validates this
pattern locally. Heleket also limits `order_id` to 128 characters.

`theme` accepts `Theme.DARK` or `Theme.LIGHT` and switches the payment page UI theme.
`lifetime` is in seconds; Heleket accepts values from 300 to 43200 (default 3600). It accepts
`Lifetime` enum members as well as plain integers.

## Getting payment information

Pass either `uuid` or `order_id`:

```python
payment = await payment_service.payment_info(order_id="order_3331")
# or
payment = await payment_service.payment_info(uuid="<payment_uuid>")
```

If both are passed, the API identifies the invoice by `order_id`. If neither is passed,
Pydantic raises `ValidationError` locally before sending the request. The same rule applies to
`get_aml_links()` and `refund_payment()`.

## Refunds

```python
result = await payment_service.refund_payment(
    refund_address="<wallet_address>",
    is_subtract=False,
    uuid="<payment_uuid>",
    amount="1",
)
print(result)  # empty list on success
```

`is_subtract=True` takes the commission from the merchant balance;
`is_subtract=False` reduces the refunded amount by the commission. If both `uuid` and
`order_id` are passed, `uuid` takes precedence. The refund request is signed with
`payout_api_key`.

## Payment history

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

To fetch the next page, pass `history.paginate.nextCursor` back as `cursor`:

```python
next_page = await payment_service.payment_history(
    date_from=datetime(2026, 1, 1),
    date_to=datetime(2026, 12, 31),
    cursor=history.paginate.nextCursor,
)
```

`cursor` is sent as a query parameter, while `date_from` and `date_to` go in the request body.
`nextCursor` is `None` on the last page.

Dates are sent as `%Y-%m-%d %H:%M:%S` without a timezone. Heleket operates in UTC+3,
so pass dates in that timezone.

## Testing and resending webhooks

`test_webhook()` sends a payment test webhook to `url_callback` and returns an empty list:

```python
result = await payment_service.test_webhook(
    url_callback="https://example.com/heleket/webhook",
    currency=CryptoCurrency.USDT,
    network=Network.ETH,
    order_id="order_3331",
)
print(result)  # []
```

`status` defaults to `PaymentStatus.PAID`. `uuid` and `order_id` are optional; if neither is
provided, Heleket sends a test webhook for a test invoice.

`resend_webhook()` resends the webhook for an existing invoice. Only finalized invoices
(`wrong_amount`, `paid` or `paid_over`) created with `url_callback` can be resent. Pass either
`uuid` or `order_id`; if both are provided, `order_id` takes precedence:

```python
await payment_service.resend_webhook(order_id="order_3331")
```

See [Webhooks](../webhooks.md) for verifying incoming webhooks.

## Other methods

```python
# AML questionnaire links (uuid or order_id)
aml_links = await payment_service.get_aml_links(order_id="order_3331")

# QR code for the payment page (base64-encoded image)
qr = await payment_service.generate_qr_code(payment_uuid="<payment_uuid>")

# Available payment services: currencies, networks, limits and commissions
services = await payment_service.services_info()

# Discounts per currency and network
discounts = await payment_service.discount_list()
discount = await payment_service.set_discount(
    currency=CryptoCurrency.USDT,
    network=Network.ETH,
    discount_percent=5,
)
```
