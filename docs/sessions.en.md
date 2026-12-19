# Sessions

A session is the transport layer between the services and the Heleket API. Services build a
typed method object, the client passes it to the session, and the session signs the request,
sends it and returns the parsed Pydantic model.

`aioheleket` ships with `AiohttpSession`, configured through `SessionConfig`. You can also
plug in any implementation of `BaseSession`.

## How a request flows

1. A service method creates a `HeleketMethod` with the endpoint path, HTTP method, request
   fields and the expected response model.
2. `RequestBuilder` passes the merchant ID and the payment/payout API keys to the session.
3. The session serializes the method, signs the payload and sends the HTTP request.
4. The response is validated into `method.__returning__`.
5. HTTP and API failures are raised as `aioheleket.exceptions.HeleketAPIError` subclasses.

## Default session

If you do not pass `session=`, `HeleketClient` creates an `AiohttpSession` lazily when the client
first needs a session (for example, when a service getter is called or on entering the async
context manager). The underlying `aiohttp.ClientSession` is opened on the first request. The
default session:

- opens a pooled `aiohttp.ClientSession` on first use and reuses it;
- adds `User-Agent`, `Accept` and `Content-Type` headers;
- signs every request with `merchant` and `sign` headers;
- uses `payment_api_key` for payment methods and `payout_api_key` for payout methods;
- maps timeouts and connection failures to `NetworkError`;
- maps API failures to `HeleketAPIError`, `InvalidCredentialsError`, `HeleketValidationError`,
  `HeleketServerError` or `ClientDecodeError`.

## SessionConfig

`SessionConfig` controls the default `AiohttpSession`:

```python
from aioheleket import HeleketClient
from aioheleket.session import SessionConfig

client = HeleketClient(
    merchant_id="<merchant_id>",
    payment_api_key="<payment_api_key>",
    session_config=SessionConfig(
        timeout_s=30.0,
        connector_limit=20,
        connector_limit_per_host=10,
        ttl_dns_cache=600,
        proxy_url="http://127.0.0.1:8080",
        verify_ssl=True,
        user_agent="my-service/1.0",
        custom_headers={"X-Request-Source": "my-service"},
    ),
)
```

| Option | Default | Description |
| --- | --- | --- |
| `timeout_s` | `20.0` | Total request timeout in seconds. Must be greater than zero. |
| `connector_limit` | `10` | Maximum number of connections in the pool. |
| `connector_limit_per_host` | `5` | Maximum number of connections per host. |
| `ttl_dns_cache` | `300` | DNS cache TTL in seconds. |
| `proxy_url` | `None` | Proxy URL used for all requests. |
| `verify_ssl` | `True` | Verify TLS certificates. Disable only for local debugging. |
| `user_agent` | `aioheleket/<version>` | `User-Agent` header. |
| `custom_headers` | `{}` | Additional HTTP headers. |

`SessionConfig` is a frozen Pydantic model with `extra="forbid"`. Unknown options raise
`pydantic.ValidationError`. `timeout_s` must be greater than zero, both connector limits must
be at least `1`, `ttl_dns_cache` must be non-negative, and `connector_limit_per_host` cannot
exceed `connector_limit`.

The `Accept` and `Content-Type` headers are always set to `application/json` by
`AiohttpSession` and take precedence over `custom_headers`.

A runnable example is available in
[`examples/session_config_usage.py`](https://github.com/SuperFeda/aioheleket/blob/master/examples/session_config_usage.py).

## Changing the API URL

Use `api_url` to point the client at another host:

```python
client = HeleketClient(
    merchant_id="<merchant_id>",
    payment_api_key="<payment_api_key>",
    api_url="https://api.heleket.com/v1",
)
```

`api_url` is used only when the client creates the default session. If you pass `session=`,
configure the base URL on your session instead.

## Closing the session

Close the client when you are done:

```python
await client.close_session()
```

Or use the client as an async context manager:

```python
async with HeleketClient(
    merchant_id="<merchant_id>",
    payment_api_key="<payment_api_key>",
) as client:
    ...
```

If the client owns the session, `close_session()` closes it and clears the cached services and
request builder. It is safe to call more than once, and the client can be reused afterwards: a
new `AiohttpSession` and connection pool are created lazily on the next use. For an external
session passed with `session=`, `close_session()` does nothing: the session stays open and the
cached services are kept. Leaving the async context manager calls `close_session()`, so it has
the same ownership rules.

## Using an external session

Pass an existing session with `session=...`:

```python
from aioheleket import HeleketClient
from aioheleket.session import AiohttpSession, SessionConfig

session = AiohttpSession(config=SessionConfig(timeout_s=10.0))
client = HeleketClient(
    merchant_id="<merchant_id>",
    payment_api_key="<payment_api_key>",
    session=session,
)

try:
    payment_service = client.payment_service()
    ...
finally:
    await session.close()
```

When an external session is supplied:

- the client does not create a session;
- `session_config` and `api_url` are ignored for that session;
- `close_session()` does not close it;
- you own its lifecycle and must close it yourself.

This is useful for sharing a connection pool between several clients or for integrating
`aioheleket` into an application that already manages HTTP clients.

## Implementing a custom session

Subclass `BaseSession` and implement two methods:

```python
from aioheleket.typings.base import BaseSession, HeleketMethod, HeleketResponse


class MySession(BaseSession):
    async def send_request(
        self,
        merchant_id: str,
        payout_key: str | None,
        payment_key: str | None,
        method: HeleketMethod[HeleketResponse],
    ) -> HeleketResponse:
        ...

    async def close(self) -> None:
        ...
```

### What the method object contains

| Attribute | Meaning |
| --- | --- |
| `__api_method__` | Endpoint path, possibly with `{field}` placeholders. |
| `__http_method__` | `GET` or `POST`. |
| `__returning__` | Response model class used to validate the result. |
| `__api_key_type__` | `payment` or `payout`; selects the key to sign with. |
| `__query_fields__` | Field names sent as query parameters. |
| `__path_fields__` | Field names substituted into the URL path. |

### Building the request

```python
import base64
import hashlib
import json
from urllib.parse import quote

api_key = payment_key if method.__api_key_type__ == "payment" else payout_key
if not api_key:
    raise ValueError(f"Method {method.__api_method__} requires a {method.__api_key_type__} API key.")

payload = method.model_dump(
    mode="json",
    by_alias=True,
    exclude_none=True,
    exclude=set(method.__path_fields__) | set(method.__query_fields__),
)
query = method.model_dump(
    mode="json",
    by_alias=True,
    exclude_none=True,
    include=set(method.__query_fields__),
    exclude=set(method.__path_fields__),
) or None

body = json.dumps(payload, separators=(",", ":")) if payload else ""
sign = hashlib.md5(
    base64.b64encode(body.encode("utf-8")) + api_key.encode("utf-8")
).hexdigest()

endpoint = method.__api_method__
for key, value in method.model_dump(by_alias=False, exclude_none=True).items():
    endpoint = endpoint.replace(f"{{{key}}}", quote(str(value), safe=""))

url = f"{api_url.rstrip('/')}/{endpoint.lstrip('/')}"
headers = {"merchant": merchant_id, "sign": sign}
```

Use `mode="json"` when serializing. A plain `model_dump()` keeps `UUID` and `datetime`
objects, which `json.dumps` rejects and which query-string encoders may convert incorrectly.

### Parsing the response

On success, validate `body["result"]` against `method.__returning__`:

```python
from pydantic import TypeAdapter

return TypeAdapter(method.__returning__).validate_python(body["result"])
```

Map failures to the library exceptions:

| Situation | Exception |
| --- | --- |
| Transport error, timeout, connection failure | `NetworkError` |
| Non-JSON response with HTTP `4xx`/`5xx` | `HeleketAPIError` |
| HTTP `5xx` with a JSON body | `HeleketServerError` |
| HTTP `401` with a JSON body | `InvalidCredentialsError` |
| Other HTTP `4xx` or `state != 0` with field errors | `HeleketValidationError` |
| Other API error | `HeleketAPIError` |
| Missing `result` field in a successful response | `HeleketAPIError` |
| Non-object JSON body (`[]`, `null`, ...) with a status below `400` | `ClientDecodeError` |
| Other body that cannot be decoded or validated | `ClientDecodeError` |

For non-JSON responses with HTTP `4xx`/`5xx`, the raw body text is used as the
`HeleketAPIError` message. For a valid JSON body that is not an object, the HTTP status
still selects the exception: statuses below `400` raise `ClientDecodeError`, HTTP `401`
raises `InvalidCredentialsError`, HTTP `5xx` raises `HeleketServerError`, and other `4xx`
statuses raise `HeleketAPIError`.

### Complete example

A full `HttpxSession` implementation, including signing, query serialization, response
validation and error mapping, lives in
[`examples/httpx_session.py`](https://github.com/SuperFeda/aioheleket/blob/master/examples/httpx_session.py).
Install `httpx` before running it:

```shell
pip install "httpx>=0.27"
```

`httpx` is not a dependency of `aioheleket`. The example ignores
`SessionConfig.ttl_dns_cache` because httpx has no DNS cache TTL setting, and maps
`connector_limit_per_host` to `max_keepalive_connections`.

??? example "HttpxSession (compact implementation)"

    ```python
    import base64
    import hashlib
    import json
    from typing import Optional, Union, cast
    from urllib.parse import quote

    import httpx
    from pydantic import TypeAdapter

    from aioheleket.exceptions import (
        ClientDecodeError,
        HeleketAPIError,
        HeleketServerError,
        HeleketValidationError,
        InvalidCredentialsError,
        NetworkError,
    )
    from aioheleket.session import SessionConfig
    from aioheleket.typings.aliases import JsonObject
    from aioheleket.typings.base import API_URL, BaseSession, HeleketMethod, HeleketResponse


    class HttpxSession(BaseSession):
        """Heleket transport backed by ``httpx.AsyncClient``."""

        def __init__(
            self,
            api_url: Optional[str] = None,
            config: Optional[SessionConfig] = None,
        ) -> None:
            self._api_url = api_url or API_URL
            self._config = config or SessionConfig()
            self._client: Optional[httpx.AsyncClient] = None

        def _get_client(self) -> httpx.AsyncClient:
            if self._client is None or self._client.is_closed:
                self._client = httpx.AsyncClient(
                    timeout=httpx.Timeout(self._config.timeout_s),
                    limits=httpx.Limits(
                        max_connections=self._config.connector_limit,
                        max_keepalive_connections=self._config.connector_limit_per_host,
                    ),
                    verify=self._config.verify_ssl,
                    proxy=str(self._config.proxy_url) if self._config.proxy_url else None,
                    headers={
                        "User-Agent": self._config.user_agent,
                        **self._config.custom_headers,
                        "Accept": "application/json",
                        "Content-Type": "application/json",
                    },
                )
            return self._client

        @staticmethod
        def _format_json(data: Optional[JsonObject]) -> str:
            return json.dumps(data, separators=(",", ":"))

        @staticmethod
        def _gen_sign(api_key: str, data: str) -> str:
            encoded_data = base64.b64encode(data.encode("utf-8"))
            return hashlib.md5(encoded_data + api_key.encode("utf-8")).hexdigest()

        async def send_request(
            self,
            merchant_id: str,
            payout_key: Union[None, str],
            payment_key: Union[None, str],
            method: HeleketMethod[HeleketResponse],
        ) -> HeleketResponse:
            api_key = payment_key if method.__api_key_type__ == "payment" else payout_key
            if not api_key:
                raise ValueError(
                    f"Method {method.__api_method__} requires a {method.__api_key_type__} API key."
                )

            payload = method.model_dump(
                mode="json",
                by_alias=True,
                exclude_none=True,
                exclude=set(method.__path_fields__) | set(method.__query_fields__),
            )
            query = method.model_dump(
                mode="json",
                by_alias=True,
                exclude_none=True,
                include=set(method.__query_fields__),
                exclude=set(method.__path_fields__),
            ) or None
            body = self._format_json(payload) if payload else ""

            endpoint = method.__api_method__
            for key, value in method.model_dump(by_alias=False, exclude_none=True).items():
                endpoint = endpoint.replace(f"{{{key}}}", quote(str(value), safe=""))
            url = f"{self._api_url.rstrip('/')}/{endpoint.lstrip('/')}"

            try:
                response = await self._get_client().request(
                    method.__http_method__,
                    url,
                    headers={
                        "merchant": merchant_id,
                        "sign": self._gen_sign(api_key=api_key, data=body),
                    },
                    content=body or None,
                    params=query,
                )
            except (httpx.RequestError, OSError) as exc:
                raise NetworkError(
                    message="Failed to get response",
                    method=method.__api_method__,
                ) from exc

            return self._handle_response(response, method)

        @staticmethod
        def _handle_response(
            response: httpx.Response,
            method: HeleketMethod[HeleketResponse],
        ) -> HeleketResponse:
            api_method = method.__api_method__
            try:
                body = response.json()
            except Exception as exc:
                if response.status_code >= 400:
                    raise HeleketAPIError(
                        message=response.text,
                        method=api_method,
                        status_code=response.status_code,
                    ) from exc
                raise ClientDecodeError(
                    message=f"Failed to decode response. {response.text}",
                    method=api_method,
                ) from exc

            if not isinstance(body, dict):
                message = f"Failed to get JSON data. Response = {body}"
                if response.status_code >= 500:
                    raise HeleketServerError(
                        message=message,
                        status_code=response.status_code,
                        method=api_method,
                    )
                if response.status_code == 401:
                    raise InvalidCredentialsError(
                        message=message,
                        status_code=response.status_code,
                        method=api_method,
                    )
                if response.status_code >= 400:
                    raise HeleketAPIError(
                        message=message,
                        status_code=response.status_code,
                        method=api_method,
                    )
                raise ClientDecodeError(
                    message=message,
                    status_code=response.status_code,
                    method=api_method,
                )

            errors = body.get("errors")
            has_errors = isinstance(errors, dict)

            if response.status_code >= 500:
                raise HeleketServerError(
                    message=body.get("message", "Heleket server error"),
                    json_response=body,
                    status_code=response.status_code,
                    method=api_method,
                    errors=errors if has_errors else None,
                )

            if response.status_code == 401:
                raise InvalidCredentialsError(
                    message=body.get("message", "Invalid credentials"),
                    json_response=body,
                    status_code=response.status_code,
                    method=api_method,
                )

            if response.status_code >= 400 or body.get("state") != 0:
                if has_errors:
                    raise HeleketValidationError(
                        message=body.get("message", "Heleket validation error"),
                        json_response=body,
                        status_code=response.status_code,
                        errors=errors,
                        method=api_method,
                    )
                raise HeleketAPIError(
                    message=body.get("message", "HeleketAPI error"),
                    json_response=body,
                    status_code=response.status_code,
                    method=api_method,
                )

            result = body.get("result", None)
            if "result" not in body:
                raise HeleketAPIError(
                    "Failed to get result",
                    json_response=body,
                    status_code=response.status_code,
                    method=api_method,
                )

            try:
                return cast(
                    HeleketResponse,
                    TypeAdapter(method.__returning__).validate_python(result),
                )
            except Exception as exc:
                raise ClientDecodeError(
                    message="Failed to parse response",
                    method=api_method,
                ) from exc

        async def close(self) -> None:
            if self._client is not None and not self._client.is_closed:
                await self._client.aclose()
                self._client = None
    ```

Then use it like any other session:

```python
import asyncio

from aioheleket import HeleketClient
from my_project.httpx_session import HttpxSession


async def main() -> None:
    session = HttpxSession()
    client = HeleketClient(
        merchant_id="<merchant_id>",
        payment_api_key="<payment_api_key>",
        session=session,
    )

    try:
        services = await client.payment_service().services_info()
        print(services)
    finally:
        await session.close()


if __name__ == "__main__":
    asyncio.run(main())
```

### Implementation checklist

- `send_request()` returns an instance of `method.__returning__`.
- The signature is computed from the exact JSON body that is sent.
- Path fields go into the URL, query fields go into the query string, and the rest goes into
  the body.
- UUID and datetime values are serialized with `mode="json"`.
- Failures use the exceptions from `aioheleket.exceptions`.
- `close()` is safe to call more than once.
- The session is not shared between event loops.
