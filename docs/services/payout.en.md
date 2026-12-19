# PayoutService

`PayoutService` works with payouts and transfers: creating payouts, calculating the withdrawal
amount, moving funds between business and personal wallets, and reading payout history.

## Requirements

- `payout_api_key` passed to `HeleketClient`.

Payouts through the API are made only from your **business wallet** balances.

!!! note
    `test_webhook()` is sent with the payment key, so the client also needs
    `payment_api_key` if you plan to send payout test webhooks.

## Getting the service

```python
from aioheleket import HeleketClient

client = HeleketClient(
    merchant_id="<merchant_id>",
    payout_api_key="<payout_api_key>",
)
payout_service = client.payout_service()
```

## Methods

| aioheleket method | HeleketAPI method |
| --- | --- |
| `PayoutService.create_invoice()` | `/payout` |
| `PayoutService.calc()` | `/payout/calc` |
| `PayoutService.transfer_to_personal_wallet()` | `/transfer/to-personal` |
| `PayoutService.transfer_to_business_wallet()` | `/transfer/to-business` |
| `PayoutService.payout_info()` | `/payout/info` |
| `PayoutService.payout_history()` | `/payout/list` |
| `PayoutService.services_info()` | `/payout/services` |
| `PayoutService.test_webhook()` | `/test-webhook/payout` |

## Creating a payout

```python
import asyncio

from aioheleket import CryptoCurrency, HeleketClient, Network, Priority


async def main() -> None:
    client = HeleketClient(
        merchant_id="<merchant_id>",
        payout_api_key="<payout_api_key>",
    )
    payout_service = client.payout_service()

    payout = await payout_service.create_invoice(
        amount="4",
        currency=CryptoCurrency.USDT,
        network=Network.TRON,
        order_id="payout_3331",
        address="<recipient_wallet_address>",
        is_subtract=False,
        priority=Priority.RECOMMENDED,
    )
    print(payout.uuid)
    print(payout.status)
    print(payout.txid)

    await client.close_session()


if __name__ == "__main__":
    asyncio.run(main())
```

`is_subtract=True` deducts the withdrawal fee from your balance;
`is_subtract=False` deducts it from the payout amount.

If `currency` is a fiat currency (for example `FiatCurrency.USD`), `to_currency` is required.
`from_currency` allows converting the withdrawal from your USDT balance (only USDT is
supported). For TON, `memo` can carry an additional recipient identifier. `priority` affects
the withdrawal fee and is applied only to BTC, ETH, POLYGON and BSC networks.

!!! warning "`order_id` limits differ between methods"
    `create_invoice()` accepts an `order_id` up to 100 characters, but `payout_info()` accepts
    only up to 32 characters. The SDK validates only the allowed character pattern locally; the
    length limits are enforced by Heleket. Keep payout order IDs at 32 characters or less if you
    plan to look the payout up by `order_id` later.

## Calculating the withdrawal amount

```python
calculation = await payout_service.calc(
    amount="4",
    address="<recipient_wallet_address>",
    currency=CryptoCurrency.USDT,
    is_subtract=False,
    network=Network.TRON,
)
print(calculation.commission)
print(calculation.merchant_amount)
print(calculation.payout_amount)
```

## Transfers between wallets

```python
to_personal = await payout_service.transfer_to_personal_wallet(
    amount="4",
    currency=CryptoCurrency.USDT,
)
print(to_personal.user_wallet_transaction_uuid)
print(to_personal.user_wallet_balance)

to_business = await payout_service.transfer_to_business_wallet(
    amount="4",
    currency=CryptoCurrency.USDT,
)
print(to_business.merchant_transaction_uuid)
print(to_business.merchant_balance)
```

Both methods expect a cryptocurrency code (for example `CryptoCurrency.USDT`).

## Payout information and history

```python
payout = await payout_service.payout_info(order_id="payout_3331")
# or
payout = await payout_service.payout_info(uuid="<payout_uuid>")

history = await payout_service.payout_history()
for item in history.items:
    print(item.uuid, item.status, item.amount)

# Next page (cursor is sent as a query parameter)
if history.paginate.nextCursor:
    next_page = await payout_service.payout_history(cursor=history.paginate.nextCursor)

# Available payout services: currencies, networks, limits and commissions
services = await payout_service.services_info()
```

If both `uuid` and `order_id` are passed to `payout_info()`, the payout is identified by
`order_id`. If neither is passed, Pydantic raises `ValidationError` locally.

`date_from` and `date_to` in `payout_history()` are formatted as `%Y-%m-%d %H:%M:%S` without a
timezone. Heleket operates in UTC+3, so pass dates in that timezone.

## Testing webhook

`test_webhook()` sends a payout test webhook to `url_callback` and returns an empty list:

```python
result = await payout_service.test_webhook(
    url_callback="https://example.com/heleket/webhook",
    currency=CryptoCurrency.USDT,
    network=Network.TRON,
    order_id="payout_3331",
)
print(result)  # []
```

`status` defaults to `PayoutStatus.PAID`. `uuid` and `order_id` are optional; if neither is
provided, Heleket sends a test webhook for a test payout.

This request is authenticated with the payment API key, so the client must have both
`payout_api_key` and `payment_api_key`. See [Webhooks](../webhooks.md) for verifying incoming
webhooks.
