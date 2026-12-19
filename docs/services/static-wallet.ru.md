# StaticWalletService

`StaticWalletService` отвечает за статические кошельки: создание постоянного адреса для
валюты и сети, генерацию QR-кодов, блокировку кошелька и возврат средств с заблокированного
адреса.

## Требования

- `payment_api_key`, переданный в `HeleketClient`.

## Получение сервиса

```python
from aioheleket import HeleketClient

client = HeleketClient(
    merchant_id="<merchant_id>",
    payment_api_key="<payment_api_key>",
)
static_wallet_service = client.static_wallet_service()
```

## Методы

| aioheleket метод | HeleketAPI метод |
| --- | --- |
| `StaticWalletService.create_wallet()` | `/wallet` |
| `StaticWalletService.block_wallet()` | `/wallet/block-address` |
| `StaticWalletService.generate_qr_code()` | `/wallet/qr` |
| `StaticWalletService.blocked_address_refund()` | `/wallet/blocked-address-refund` |
| `StaticWalletService.test_webhook()` | `/test-webhook/wallet` |

## Создание статического кошелька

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
    Создание статического кошелька стоит разовую комиссию 2 TRX. Она списывается во время
    первой транзакции.

!!! warning "Лимиты `order_id` различаются между методами"
    `create_wallet()` принимает `order_id` длиной до 100 символов, а `block_wallet()` и
    `blocked_address_refund()` — только до 32 символов. SDK проверяет локально только
    допустимые символы; ограничения длины контролирует Heleket. Если вы планируете блокировать
    или возвращать средства по `order_id`, держите его длину в пределах 32 символов.

## QR-код

```python
qr = await static_wallet_service.generate_qr_code(wallet_uuid=wallet.uuid)
print(qr.image)  # изображение в base64
```

## Блокировка кошелька

```python
result = await static_wallet_service.block_wallet(
    order_id="wal_usdt",
    is_force_refund=True,
)
print(result.uuid, result.status)
```

После блокировки новые платежи больше не зачисляются на кошелёк. При
`is_force_refund=True` все входящие платежи возвращаются на адреса отправителей.

Передайте либо `uuid`, либо `order_id`; если переданы оба, кошелёк идентифицируется по
`order_id`.

## Возврат с заблокированного адреса

```python
refund = await static_wallet_service.blocked_address_refund(
    refund_address="<wallet_address>",
    order_id="wal_usdt",
)
print(refund.commission)
print(refund.amount)
```

Возврат с заблокированного адреса можно сделать только один раз. Передайте либо `uuid`,
либо `order_id`; если переданы оба, кошелёк идентифицируется по `uuid`.

## Тестовый вебхук

`test_webhook()` отправляет тестовый вебхук статического кошелька на `url_callback` и
возвращает пустой список. Запрос авторизуется payment-ключом. `status` по умолчанию равен
`StaticWalletStatus.PAID`.

В отличие от тестовых вебхуков платежа и выплаты, `StaticWalletService.test_webhook()`
требует `uuid` или `order_id`; если не передан ни один из них, Pydantic выбросит
`ValidationError` до отправки запроса.

```python
result = await static_wallet_service.test_webhook(
    url_callback="https://example.com/heleket/webhook",
    currency=CryptoCurrency.USDT,
    network=Network.TRON,
    order_id="wal_usdt",
)
print(result)  # []
```

Проверка входящих вебхуков описана в разделе [Вебхуки](../webhooks.md).
