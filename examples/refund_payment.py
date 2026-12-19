"""Refund a paid invoice.

Refund requests are authenticated with ``payout_api_key``, so the client must
be created with both the payment and payout API keys.
"""

import asyncio

from aioheleket import HeleketClient, PaymentStatus


async def main() -> None:
    async with HeleketClient(
        merchant_id="<merchant_id>",
        payment_api_key="<payment_api_key>",
        payout_api_key="<payout_api_key>",
    ) as client:
        payment_service = client.payment_service()

        payment = await payment_service.payment_info(order_id="order_3331")
        if payment.status not in (PaymentStatus.PAID.value, PaymentStatus.PAID_OVER.value):
            print("Invoice cannot be refunded in status:", payment.status)
            return

        result = await payment_service.refund_payment(
            refund_address="<refund_wallet_address>",
            is_subtract=False,
            uuid=payment.uuid,
            amount="1",
        )
        print("Refund result:", result)


if __name__ == "__main__":
    asyncio.run(main())
