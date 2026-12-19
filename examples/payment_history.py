"""Read payment history and fetch the next page with a cursor."""

import asyncio
from datetime import datetime

from aioheleket import HeleketClient


async def main() -> None:
    async with HeleketClient(
        merchant_id="<merchant_id>",
        payment_api_key="<payment_api_key>",
    ) as client:
        payment_service = client.payment_service()

        history = await payment_service.payment_history(
            date_from=datetime(year=2026, month=1, day=1),
            date_to=datetime(year=2026, month=12, day=31),
        )
        for payment in history.items:
            print(payment.uuid, payment.order_id, payment.payment_status)

        cursor = history.paginate.nextCursor
        if cursor is not None:
            next_page = await payment_service.payment_history(cursor=cursor)
            for payment in next_page.items:
                print(payment.uuid, payment.order_id, payment.payment_status)


if __name__ == "__main__":
    asyncio.run(main())
