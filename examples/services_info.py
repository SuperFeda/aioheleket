"""List available payout and payment services with limits and commissions."""

import asyncio

from aioheleket import HeleketClient


async def main() -> None:
    async with HeleketClient(
        merchant_id="<merchant_id>",
        payment_api_key="<payment_api_key>",
        payout_api_key="<payout_api_key>",
    ) as client:
        print("Payout services:")
        for service in await client.payout_service().services_info():
            print(service.currency, service.network, service.commission)

        print("\nPayment services:")
        for service in await client.payment_service().services_info():
            print(service.currency, service.network, service.commission)


if __name__ == "__main__":
    asyncio.run(main())
