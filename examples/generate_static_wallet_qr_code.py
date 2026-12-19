"""Create a static wallet and print the base64-encoded QR code for its address."""

import asyncio

from aioheleket import CryptoCurrency, HeleketClient, Network


async def main() -> None:
    async with HeleketClient(
        merchant_id="<merchant_id>",
        payment_api_key="<payment_api_key>",
    ) as client:
        static_wallet_service = client.static_wallet_service()

        wallet = await static_wallet_service.create_wallet(
            currency=CryptoCurrency.USDT,
            network=Network.ETH,
            order_id="wallet_order_id",
        )
        print("Wallet address:", wallet.address)

        qr = await static_wallet_service.generate_qr_code(wallet.uuid)
        print("QR code (base64):", qr.image)


if __name__ == "__main__":
    asyncio.run(main())
