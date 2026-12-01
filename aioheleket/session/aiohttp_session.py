import asyncio
import base64
import hashlib
import json
from typing import Any, Dict, Final, Optional, Union, cast
from urllib.parse import quote

from aiohttp import ClientError, ClientSession, ClientTimeout, TCPConnector
from pydantic import TypeAdapter

from aioheleket.exceptions import (
    ClientDecodeError,
    HeleketAPIError,
    HeleketServerError,
    HeleketValidationError,
    NetworkError,
)
from aioheleket.typings.aliases import JsonObject
from aioheleket.typings.base import API_URL, BaseSession, HeleketMethod, HeleketResponse

from .session_config import SessionConfig

CLIENT_ERROR_CODE: Final[int] = 400
SERVER_ERROR_CODE: Final[int] = 500


class AiohttpSession(BaseSession):
    def __init__(
        self,
        api_url: Optional[str] = None,
        config: Optional[SessionConfig] = None,
    ):
        self._session: Optional[ClientSession] = None
        self._api_url = api_url or API_URL
        self._config = config or SessionConfig()

    def _get_session(self) -> ClientSession:
        """Return the pooled session, opening one on first use."""
        if self._session is None or self._session.closed:
            content_type = {
                "Accept": "application/json",
                "Content-Type": "application/json",
            }
            headers = {
                "User-Agent": self._config.user_agent,
                **self._config.custom_headers,
                **content_type,
            }
            timeout = ClientTimeout(total=self._config.timeout_s)
            connector = TCPConnector(
                limit=self._config.connector_limit,
                limit_per_host=self._config.connector_limit_per_host,
                ttl_dns_cache=self._config.ttl_dns_cache,
                ssl=self._config.verify_ssl,
                enable_cleanup_closed=True,
                force_close=False,
            )
            self._session = ClientSession(
                connector=connector,
                timeout=timeout,
                headers=headers,
            )
        return self._session

    @staticmethod
    def _format_json(data: Optional[JsonObject]) -> str:
        return json.dumps(data, separators=(",", ":"))

    @staticmethod
    def _gen_sign(api_key: str, data: str) -> str:
        encoded_data = base64.b64encode(data.encode("utf-8"))
        encoded_api_key = api_key.encode("utf-8")
        return hashlib.md5(encoded_data + encoded_api_key).hexdigest()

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
            method: The method object describing the request.

        Returns:
            An instance of the method's ``__returning__`` model.
        """
        api_key = payment_key if method.__api_key_type__ == "payment" else payout_key
        if not api_key:
            raise ValueError(f"Method {method.__api_method__} is required {method.__api_key_type__} API key.")

        url = self._build_url(method)
        payload = self._build_payload(method)
        query = self._build_query(method) or None
        formatted_payload = self._format_json(payload) if payload else ""

        headers = {
            "merchant": merchant_id,
            "sign": self._gen_sign(api_key=api_key, data=formatted_payload),
        }

        proxy = str(self._config.proxy_url) if self._config.proxy_url is not None else None

        return await self._request(
            method=method,
            url=url,
            headers=headers,
            data=formatted_payload,
            query=query,
            proxy=proxy,
        )

    async def _request(
        self,
        method: HeleketMethod[HeleketResponse],
        url: str,
        headers: Dict[str, Any],
        data: Optional[str] = None,
        query: Optional[Dict[str, Any]] = None,
        proxy: Optional[str] = None,
    ) -> HeleketResponse:
        try:
            session = self._get_session()
            async with session.request(
                method=method.__http_method__,
                url=url,
                headers=headers,
                data=data,
                params=query,
                proxy=proxy,
            ) as response:
                return await self._handle_response(response, method)
        except (asyncio.TimeoutError, ClientError, OSError) as exc:
            raise NetworkError(
                message="Failed to get response",
                method=method.__api_method__,
            ) from exc

    def _build_url(self, method: HeleketMethod[Any]) -> str:
        """
        Substitute ``{field}`` placeholders into the path.

        Args:
            method: The method object supplying the field values.

        Returns:
            The full URL, and the field names the path consumed so the caller
            can keep them out of the query string or body.
        """
        endpoint = method.__api_method__
        for key, value in method.model_dump(by_alias=False, exclude_none=True).items():
            placeholder = f"{{{key}}}"
            if placeholder in endpoint:
                endpoint = endpoint.replace(placeholder, quote(str(value), safe=""))

        return f'{self._api_url.rstrip("/")}/{endpoint.lstrip("/")}'

    @staticmethod
    def _build_payload(method: HeleketMethod[Any]) -> JsonObject:
        """
        Serialize a method to JSON-primitive values, minus the path fields.

        Args:
            method: The method object to serialize.

        Returns:
            Alias-keyed values ready for a query string or JSON body.

        Note:
            Serializing in JSON mode matters. A plain dump leaves ``UUID`` and
            ``datetime`` objects in place, which yarl silently coerces -- a
            UUID becomes its 128-bit integer -- and which ``json.dumps``
            rejects outright.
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

        For POST requests, only explicitly declared query fields
        are included.

        For GET requests, all fields except path fields
        are included.
        """
        return method.model_dump(
            mode="json",
            by_alias=True,
            exclude_none=True,
            include=set(method.__query_fields__),
            exclude=set(method.__path_fields__),
        )

    @staticmethod
    async def _handle_response(
        response: Any,
        method: HeleketMethod[HeleketResponse],
    ) -> HeleketResponse:
        """
        Turn a raw response into the method's model, or an exception.

        Args:
            response: The aiohttp response.
            method: The method object, read for its return model.

        Returns:
            An instance of the method's ``__returning__`` model.
        """
        status = response.status
        api_method = method.__api_method__

        try:
            body = await response.json()
        except Exception as decode_exc:
            text = await response.text()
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

        result = body.get("result", None)
        has_result_in_body = "result" in body
        if not has_result_in_body:
            raise HeleketAPIError(
                "Failed to get result",
                status_code=status,
                json_response=body,
                method=api_method,
            )

        try:
            validated_response = TypeAdapter(method.__returning__).validate_python(result)
            return cast(HeleketResponse, validated_response)
        except Exception as exc:
            raise ClientDecodeError(
                message="Failed to parse response",
                method=api_method,
            ) from exc

    async def close(self) -> None:
        """Close the connection pool if this session opened one."""
        if self._session is not None and not self._session.closed:
            await self._session.close()
            self._session = None
