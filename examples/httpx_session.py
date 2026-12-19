"""
Example of a custom Heleket transport built on ``httpx``.

The session implements ``BaseSession`` and mirrors ``AiohttpSession``:

* signs requests with the merchant API key;
* sends JSON bodies for POST methods and query parameters for GET methods;
* maps HTTP and API failures to ``aioheleket.exceptions``.

Install the optional dependency before running:

    pip install "httpx>=0.27"
    uv add "httpx>=0.27"
"""

import asyncio
import json
from typing import Any, Dict, Final, Optional, Union, cast
from urllib.parse import quote

import httpx
from pydantic import TypeAdapter

from aioheleket import HeleketClient
from aioheleket.exceptions import (
    ClientDecodeError,
    HeleketAPIError,
    HeleketServerError,
    HeleketValidationError,
    InvalidCredentialsError,
    NetworkError,
)
from aioheleket.session import SessionConfig
from aioheleket.signature import create_signature
from aioheleket.typings.aliases import JsonObject
from aioheleket.typings.base import API_URL, BaseSession, HeleketMethod, HeleketResponse

CLIENT_ERROR_CODE: Final[int] = 400
SERVER_ERROR_CODE: Final[int] = 500
UNAUTHORIZED_CODE: Final[int] = 401


class HttpxSession(BaseSession):
    """
    Heleket transport backed by ``httpx.AsyncClient``.

    The underlying client is created lazily and reused until ``close`` is called.

    Args:
        api_url: Base API URL. Defaults to ``https://api.heleket.hk/v1``.
        config: Connection, timeout and header settings. Defaults to ``SessionConfig``.

    Note:
        ``SessionConfig.ttl_dns_cache`` is ignored because httpx does not expose a
        DNS cache TTL. ``connector_limit_per_host`` is mapped to
        ``max_keepalive_connections``; httpx limits are global, not per-host.
    """

    def __init__(
        self,
        api_url: Optional[str] = None,
        config: Optional[SessionConfig] = None,
    ) -> None:
        self._client: Optional[httpx.AsyncClient] = None
        self._api_url = api_url or API_URL
        self._config = config or SessionConfig()

    def _get_client(self) -> httpx.AsyncClient:
        """Return the pooled client, creating it on first use."""
        if self._client is None or self._client.is_closed:
            headers = {
                "User-Agent": self._config.user_agent,
                **self._config.custom_headers,
                "Accept": "application/json",
                "Content-Type": "application/json",
            }
            self._client = httpx.AsyncClient(
                timeout=httpx.Timeout(self._config.timeout_s),
                limits=httpx.Limits(
                    max_connections=self._config.connector_limit,
                    max_keepalive_connections=self._config.connector_limit_per_host,
                ),
                verify=self._config.verify_ssl,
                proxy=str(self._config.proxy_url) if self._config.proxy_url else None,
                headers=headers,
                follow_redirects=True,
                trust_env=False,
            )
        return self._client

    @staticmethod
    def _format_json(data: Optional[JsonObject]) -> str:
        """
        Serialize a JSON object with compact separators.

        Args:
            data: JSON object to serialize.

        Returns:
            Compact JSON string.
        """
        return json.dumps(data, separators=(",", ":"))

    async def send_request(
        self,
        merchant_id: str,
        payout_key: Union[None, str],
        payment_key: Union[None, str],
        method: HeleketMethod[HeleketResponse],
    ) -> HeleketResponse:
        """
        Execute an API method and return the parsed response.

        Args:
            merchant_id: Merchant identifier.
            payout_key: Payout API key.
            payment_key: Payment API key.
            method: Method object describing the request.

        Returns:
            An instance of the method's ``__returning__`` model.

        Raises:
            ValueError: If the API key required by the method is missing.
            NetworkError: If the HTTP request fails.
            HeleketAPIError: If the API returns an error or an invalid response.
        """
        api_key = payment_key if method.__api_key_type__ == "payment" else payout_key
        if not api_key:
            raise ValueError(f"Method {method.__api_method__} requires a {method.__api_key_type__} API key.")

        url = self._build_url(method)
        payload = self._build_payload(method)
        query = self._build_query(method) or None
        formatted_payload = self._format_json(payload) if payload else ""

        headers = {
            "merchant": merchant_id,
            "sign": create_signature(body=formatted_payload, api_key=api_key),
        }

        return await self._request(
            method=method,
            url=url,
            headers=headers,
            data=formatted_payload,
            query=query,
        )

    async def _request(
        self,
        method: HeleketMethod[HeleketResponse],
        url: str,
        headers: Dict[str, Any],
        data: Optional[str] = None,
        query: Optional[Dict[str, Any]] = None,
    ) -> HeleketResponse:
        """
        Send the HTTP request and parse the response.

        Args:
            method: Method being executed.
            url: Full request URL.
            headers: Request headers, including credentials.
            data: Serialized JSON body.
            query: URL query parameters.

        Returns:
            Parsed response of the method's ``__returning__`` type.

        Raises:
            NetworkError: If the request fails before a response is received.
        """
        try:
            client = self._get_client()
            response = await client.request(
                method.__http_method__,
                url,
                headers=headers,
                content=data or None,
                params=query,
            )
            return self._handle_response(response, method)
        except (httpx.RequestError, OSError) as exc:
            raise NetworkError(
                message="Failed to get response",
                method=method.__api_method__,
            ) from exc

    def _build_url(self, method: HeleketMethod[Any]) -> str:
        """
        Substitute ``{field}`` placeholders into the path.

        Args:
            method: Method object supplying the field values.

        Returns:
            Full request URL with path placeholders replaced.
        """
        endpoint = method.__api_method__
        for key, value in method.model_dump(by_alias=False, exclude_none=True).items():
            placeholder = f"{{{key}}}"
            if placeholder in endpoint:
                endpoint = endpoint.replace(placeholder, quote(str(value), safe=""))
        return f"{self._api_url.rstrip('/')}/{endpoint.lstrip('/')}"

    @staticmethod
    def _build_payload(method: HeleketMethod[Any]) -> JsonObject:
        """
        Serialize a method to JSON values, minus path and query fields.

        Args:
            method: Method object to serialize.

        Returns:
            Alias-keyed values ready for a JSON body.
        """
        exclude_fields = set(method.__path_fields__) | set(method.__query_fields__)
        return method.model_dump(
            mode="json",
            by_alias=True,
            exclude_none=True,
            exclude=exclude_fields,
        )

    @staticmethod
    def _build_query(method: HeleketMethod[Any]) -> Dict[str, str]:
        """
        Build URL query parameters.

        Args:
            method: Method object to serialize.

        Returns:
            Query parameters keyed by alias.
        """
        return method.model_dump(
            mode="json",
            by_alias=True,
            exclude_none=True,
            include=set(method.__query_fields__),
            exclude=set(method.__path_fields__),
        )

    @staticmethod
    def _handle_response(
        response: httpx.Response,
        method: HeleketMethod[HeleketResponse],
    ) -> HeleketResponse:
        """
        Turn a raw response into the method's model, or an exception.

        Args:
            response: The httpx response.
            method: Method object, read for its return model.

        Returns:
            An instance of the method's ``__returning__`` model.

        Raises:
            HeleketAPIError: If the response contains an API error.
            HeleketServerError: If the response status is 5xx.
            HeleketValidationError: If the response contains validation errors.
            ClientDecodeError: If the body cannot be decoded or validated.
            InvalidCredentialsError: If the response status is HTTP 401.
        """
        status = response.status_code
        api_method = method.__api_method__

        try:
            body = response.json()
        except Exception as decode_exc:
            text = response.text
            if status >= CLIENT_ERROR_CODE:
                raise HeleketAPIError(
                    message=text,
                    method=api_method,
                    status_code=status,
                ) from decode_exc
            raise ClientDecodeError(
                message=f"Failed to decode response. {text}",
                method=api_method,
            ) from decode_exc

        if not isinstance(body, dict):
            message = f"Failed to get JSON data. Response = {body}"
            if status >= SERVER_ERROR_CODE:
                raise HeleketServerError(
                    message=message,
                    status_code=status,
                    method=api_method,
                )
            if status == UNAUTHORIZED_CODE:
                raise InvalidCredentialsError(
                    message=message,
                    status_code=status,
                    method=api_method,
                )
            if status >= CLIENT_ERROR_CODE:
                raise HeleketAPIError(
                    message=message,
                    status_code=status,
                    method=api_method,
                )
            raise ClientDecodeError(
                message=message,
                status_code=status,
                method=api_method,
            )

        errors = body.get("errors", None)
        has_errors = isinstance(errors, dict)

        if status >= SERVER_ERROR_CODE:
            raise HeleketServerError(
                message=body.get("message", "Heleket server error"),
                json_response=body,
                status_code=status,
                method=api_method,
                errors=errors if has_errors else None,
            )

        if status == UNAUTHORIZED_CODE:
            raise InvalidCredentialsError(
                message=body.get("message", "Invalid credentials"),
                method=api_method,
                status_code=status,
                json_response=body,
            )

        if status >= CLIENT_ERROR_CODE or body.get("state") != 0:
            if has_errors:
                raise HeleketValidationError(
                    message=body.get("message", "Heleket validation error"),
                    json_response=body,
                    status_code=status,
                    errors=errors,
                    method=api_method,
                )
            raise HeleketAPIError(
                message=body.get("message", "HeleketAPI error"),
                json_response=body,
                status_code=status,
                method=api_method,
            )

        if "result" not in body:
            raise HeleketAPIError(
                message="Failed to get result",
                status_code=status,
                json_response=body,
                method=api_method,
            )

        try:
            validated_response = TypeAdapter(method.__returning__).validate_python(body["result"])
            return cast(HeleketResponse, validated_response)
        except Exception as exc:
            raise ClientDecodeError(
                message="Failed to parse response",
                method=api_method,
            ) from exc

    async def close(self) -> None:
        """Close the connection pool if this session opened one."""
        if self._client is not None and not self._client.is_closed:
            await self._client.aclose()
            self._client = None


async def main() -> None:
    session = HttpxSession(
        config=SessionConfig(
            timeout_s=30.0,
            connector_limit=20,
            connector_limit_per_host=10,
        )
    )

    client = HeleketClient(
        merchant_id="<merchant_id>",
        payment_api_key="<payment_api_key>",
        payout_api_key="<payout_api_key>",
        session=session,
    )

    try:
        payment_service = client.payment_service()
        services = await payment_service.services_info()
        for service in services:
            print(service)
    finally:
        # HeleketClient does not own the httpx session, so we close it ourselves.
        await session.close()


if __name__ == "__main__":
    asyncio.run(main())
