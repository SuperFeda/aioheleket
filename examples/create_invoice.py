"""Create an invoice and fetch its current status."""

import asyncio

from aioheleket import CryptoCurrency, HeleketClient, Lifetime, Network


async def main() -> None:
    async with HeleketClient(
        merchant_id="<merchant_id>",
        payment_api_key="<payment_api_key>",
    ) as client:
        payment_service = client.payment_service()

        payment = await payment_service.create_invoice(
            amount="2",
            currency=CryptoCurrency.USDT,
            network=Network.ETH,
            order_id="order_3331",
            lifetime=Lifetime.HOUR_5,
            url_callback="https://example.com/heleket/webhook",
        )
        print("Payment UUID:", payment.uuid)
        print("Payment URL:", payment.url)
        print("Payment status:", payment.payment_status)

        info = await payment_service.payment_info(uuid=payment.uuid)
        print("Current status:", info.payment_status)


if __name__ == "__main__":
    asyncio.run(main())
