"""Bridge between services and the HTTP session."""

from typing import Optional

from aioheleket.typings.base import BaseSession, HeleketMethod, HeleketResponse


class RequestBuilder:
    """Send API methods using a session and merchant credentials."""

    def __init__(
        self,
        session: BaseSession,
        merchant_id: str,
        payment_key: Optional[str] = None,
        payout_key: Optional[str] = None,
    ) -> None:
        """
        Initialize the request builder.

        Args:
            session: Session used to execute requests.
            merchant_id: Merchant UUID.
            payment_key: API key for payment methods.
            payout_key: API key for payout methods.
        """
        self._session = session
        self._merchant_id = merchant_id
        self._payment_key = payment_key
        self._payout_key = payout_key

    async def send_request(self, method: HeleketMethod[HeleketResponse]) -> HeleketResponse:
        """
        Execute an API method and return its parsed result.

        Args:
            method: Method describing the request and the expected response model.

        Returns:
            Parsed response of the method's ``__returning__`` type.
        """
        return await self._session.send_request(
            merchant_id=self._merchant_id,
            payout_key=self._payout_key,
            payment_key=self._payment_key,
            method=method,
        )
