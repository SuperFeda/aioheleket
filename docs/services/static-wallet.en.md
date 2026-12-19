# StaticWalletService

`StaticWalletService` works with static wallets: creating a permanent address for a currency
and network, generating QR codes, blocking a wallet and refunding funds from a blocked address.

## Requirements

- `payment_api_key` passed to `HeleketClient`.

## Getting the service

```python
from aioheleket import HeleketClient

client = HeleketClient(
    merchant_id="<merchant_id>",
    payment_api_key="<payment_api_key>",
)
static_wallet_service = client.static_wallet_service()
```

## Methods

| aioheleket method | HeleketAPI method |
| --- | --- |
| `StaticWalletService.create_wallet()` | `/wallet` |
| `StaticWalletService.block_wallet()` | `/wallet/block-address` |
| `StaticWalletService.generate_qr_code()` | `/wallet/qr` |
| `StaticWalletService.blocked_address_refund()` | `/wallet/blocked-address-refund` |
| `StaticWalletService.test_webhook()` | `/test-webhook/wallet` |

## Creating a static wallet

```python
import asyncio

from aioheleket import CryptoCurrency, HeleketClient, Network


async def main() -> None:
    client = HeleketClient(
        merchant_id="<merchant_id>",
        payment_api_key="<payment_api_key>",
    )
    static_wallet_service = client.static_wallet_service()

    wallet = await static_wallet_service.create_wallet(
        currency=CryptoCurrency.USDT,
        network=Network.ETH,
        order_id="wal_usdt",
        url_callback="https://example.com/heleket/wallet-webhook",
    )
    print(wallet.uuid)
    print(wallet.address)
    print(wallet.url)

    await client.close_session()


if __name__ == "__main__":
    asyncio.run(main())
```

!!! note
    Creating a static wallet costs a one-time commission of 2 TRX. It is charged during the
    first transaction.

!!! warning "`order_id` limits differ between methods"
    `create_wallet()` accepts an `order_id` up to 100 characters, while `block_wallet()` and
    `blocked_address_refund()` accept only up to 32 characters. The SDK validates only the
    allowed character pattern locally; the length limits are enforced by Heleket. Keep wallet
    order IDs at 32 characters or less if you plan to block or refund the wallet by `order_id`.

## QR code

```python
qr = await static_wallet_service.generate_qr_code(wallet_uuid=wallet.uuid)
print(qr.image)  # base64-encoded image
```

## Blocking a wallet

```python
result = await static_wallet_service.block_wallet(
    order_id="wal_usdt",
    is_force_refund=True,
)
print(result.uuid, result.status)
```

After blocking, new payments are no longer credited to the wallet. With
`is_force_refund=True`, all incoming payments are returned to the senders' addresses.

Pass either `uuid` or `order_id`; if both are passed, the wallet is identified by `order_id`.

## Refunding a blocked address

```python
refund = await static_wallet_service.blocked_address_refund(
    refund_address="<wallet_address>",
    order_id="wal_usdt",
)
print(refund.commission)
print(refund.amount)
```

A blocked address can be refunded only once. Pass either `uuid` or `order_id`; if both are
passed, the wallet is identified by `uuid`.

## Testing webhook

`test_webhook()` sends a static wallet test webhook to `url_callback` and returns an empty
list. It is authenticated with the payment API key. `status` defaults to
`StaticWalletStatus.PAID`.

Unlike payment and payout test webhooks, `StaticWalletService.test_webhook()` requires either
`uuid` or `order_id`; if neither is passed, Pydantic raises `ValidationError` before the
request is sent.

```python
result = await static_wallet_service.test_webhook(
    url_callback="https://example.com/heleket/webhook",
    currency=CryptoCurrency.USDT,
    network=Network.TRON,
    order_id="wal_usdt",
)
print(result)  # []
```

See [Webhooks](../webhooks.md) for verifying incoming webhooks.
