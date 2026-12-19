"""Calculate a payout, create it, and inspect its status and history."""

import asyncio

from aioheleket import CryptoCurrency, HeleketClient, Network, Priority


async def main() -> None:
    async with HeleketClient(
        merchant_id="<merchant_id>",
        payout_api_key="<payout_api_key>",
    ) as client:
        payout_service = client.payout_service()

        calculation = await payout_service.calc(
            amount="4",
            address="<recipient_wallet_address>",
            currency=CryptoCurrency.USDT,
            is_subtract=False,
            network=Network.TRON,
        )
        print("Commission:", calculation.commission)
        print("Merchant amount:", calculation.merchant_amount)
        print("Payout amount:", calculation.payout_amount)

        payout = await payout_service.create_invoice(
            amount="4",
            currency=CryptoCurrency.USDT,
            network=Network.TRON,
            order_id="payout_3331",
            address="<recipient_wallet_address>",
            is_subtract=False,
            priority=Priority.RECOMMENDED,
            url_callback="https://example.com/heleket/webhook",
        )
        print("Payout UUID:", payout.uuid)
        print("Payout status:", payout.status)

        info = await payout_service.payout_info(uuid=payout.uuid)
        print("Current status:", info.status)

        history = await payout_service.payout_history()
        for item in history.items:
            print(item.uuid, item.status, item.amount)


if __name__ == "__main__":
    asyncio.run(main())
