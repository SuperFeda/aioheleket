from typing import Optional

from aioheleket.typings.base import BaseSession, HeleketMethod, HeleketResponse


class RequestBuilder:
    def __init__(
        self,
        session: BaseSession,
        merchant_id: str,
        payment_key: Optional[str] = None,
        payout_key: Optional[str] = None,
    ) -> None:
        self._session = session
        self._merchant_id = merchant_id
        self._payment_key = payment_key
        self._payout_key = payout_key

    async def send_request(self, method: HeleketMethod[HeleketResponse]) -> HeleketResponse:
        return await self._session.send_request(
            merchant_id=self._merchant_id,
            payout_key=self._payout_key,
            payment_key=self._payment_key,
            method=method,
        )
