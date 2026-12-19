# Сессии

Сессия — это транспортный слой между сервисами и API Heleket. Сервисы создают типизированный
объект метода, клиент передаёт его сессии, а сессия подписывает запрос, отправляет его и
возвращает разобранную Pydantic-модель.

В `aioheleket` входит `AiohttpSession`, настраиваемая через `SessionConfig`. Вместо неё можно
подключить любую реализацию `BaseSession`.

## Как проходит запрос

1. Метод сервиса создаёт `HeleketMethod` с путём эндпоинта, HTTP-методом, полями запроса и
   ожидаемой моделью ответа.
2. `RequestBuilder` передаёт merchant ID и API-ключи payment/payout в сессию.
3. Сессия сериализует метод, подписывает payload и отправляет HTTP-запрос.
4. Ответ валидируется в `method.__returning__`.
5. Ошибки HTTP и API выбрасываются как наследники `aioheleket.exceptions.HeleketAPIError`.

## Сессия по умолчанию

Если не передавать `session=`, `HeleketClient` лениво создаёт `AiohttpSession`, когда клиенту
впервые нужна сессия (например, при вызове геттера сервиса или при входе в асинхронный
контекстный менеджер). Базовый `aiohttp.ClientSession` открывается при первом запросе. Сессия
по умолчанию:

- открывает переиспользуемый `aiohttp.ClientSession` с пулом соединений при первом
  использовании;
- добавляет заголовки `User-Agent`, `Accept` и `Content-Type`;
- подписывает каждый запрос заголовками `merchant` и `sign`;
- использует `payment_api_key` для payment-методов и `payout_api_key` для payout-методов;
- преобразует таймауты и ошибки соединения в `NetworkError`;
- преобразует ошибки API в `HeleketAPIError`, `InvalidCredentialsError`,
  `HeleketValidationError`, `HeleketServerError` или `ClientDecodeError`.

## SessionConfig

`SessionConfig` управляет сессией `AiohttpSession` по умолчанию:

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

| Параметр | По умолчанию | Описание |
| --- | --- | --- |
| `timeout_s` | `20.0` | Общий таймаут запроса в секундах. Должен быть больше нуля. |
| `connector_limit` | `10` | Максимальное число соединений в пуле. |
| `connector_limit_per_host` | `5` | Максимальное число соединений на один хост. |
| `ttl_dns_cache` | `300` | Время жизни DNS-кэша в секундах. |
| `proxy_url` | `None` | Прокси для всех запросов. |
| `verify_ssl` | `True` | Проверять TLS-сертификаты. Отключайте только для локальной отладки. |
| `user_agent` | `aioheleket/<version>` | Заголовок `User-Agent`. |
| `custom_headers` | `{}` | Дополнительные HTTP-заголовки. |

`SessionConfig` — неизменяемая Pydantic-модель с `extra="forbid"`. Неизвестные параметры
приводят к `pydantic.ValidationError`. `timeout_s` должен быть больше нуля, оба лимита
соединений — не меньше `1`, `ttl_dns_cache` — неотрицательным, а `connector_limit_per_host` не
может превышать `connector_limit`.

`AiohttpSession` всегда устанавливает заголовки `Accept` и `Content-Type` в
`application/json`, и они имеют приоритет над `custom_headers`.

Запускаемый пример находится в
[`examples/session_config_usage.py`](https://github.com/SuperFeda/aioheleket/blob/master/examples/session_config_usage.py).

## Смена URL API

Чтобы направить клиент на другой хост, используйте `api_url`:

```python
client = HeleketClient(
    merchant_id="<merchant_id>",
    payment_api_key="<payment_api_key>",
    api_url="https://api.heleket.com/v1",
)
```

`api_url` используется только тогда, когда клиент создаёт сессию по умолчанию. Если передан
`session=`, базовый URL нужно настроить в самой сессии.

## Закрытие сессии

Закройте клиент, когда закончили работу:

```python
await client.close_session()
```

Или используйте клиент как асинхронный контекстный менеджер:

```python
async with HeleketClient(
    merchant_id="<merchant_id>",
    payment_api_key="<payment_api_key>",
) as client:
    ...
```

Если сессия принадлежит клиенту, `close_session()` закрывает её и сбрасывает кэшированные
сервисы и request builder. Метод можно безопасно вызывать повторно, а после закрытия клиент
можно использовать снова: новый `AiohttpSession` и пул соединений будут созданы лениво при
следующем обращении. Для внешней сессии, переданной через `session=`, `close_session()` ничего
не делает: сессия остаётся открытой, а кэшированные сервисы сохраняются. Выход из асинхронного
контекстного менеджера вызывает `close_session()`, поэтому действуют те же правила
владения.

## Использование внешней сессии

Передайте существующую сессию через `session=...`:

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

Когда передана внешняя сессия:

- клиент не создаёт собственную сессию;
- `session_config` и `api_url` для неё игнорируются;
- `close_session()` её не закрывает;
- жизненным циклом сессии управляете вы и должны закрыть её сами.

Это удобно, если нужно разделить пул соединений между несколькими клиентами или встроить
`aioheleket` в приложение, которое уже управляет HTTP-клиентами.

## Собственная реализация сессии

Унаследуйтесь от `BaseSession` и реализуйте два метода:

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

### Что содержит объект метода

| Атрибут | Значение |
| --- | --- |
| `__api_method__` | Путь эндпоинта, возможно с плейсхолдерами `{field}`. |
| `__http_method__` | `GET` или `POST`. |
| `__returning__` | Класс модели ответа для валидации результата. |
| `__api_key_type__` | `payment` или `payout`; определяет ключ для подписи. |
| `__query_fields__` | Имена полей, отправляемых query-параметрами. |
| `__path_fields__` | Имена полей, подставляемых в путь URL. |

### Формирование запроса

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

Используйте `mode="json"` при сериализации. Обычный `model_dump()` оставляет объекты `UUID` и
`datetime`, которые не принимает `json.dumps`, а кодировщики query-строк могут преобразовать
их некорректно.

### Разбор ответа

При успехе валидируйте `body["result"]` через `method.__returning__`:

```python
from pydantic import TypeAdapter

return TypeAdapter(method.__returning__).validate_python(body["result"])
```

Сопоставляйте ошибки с исключениями библиотеки:

| Ситуация | Исключение |
| --- | --- |
| Ошибка транспорта, таймаут, сбой соединения | `NetworkError` |
| Не-JSON ответ с HTTP `4xx`/`5xx` | `HeleketAPIError` |
| HTTP `5xx` с JSON-телом | `HeleketServerError` |
| HTTP `401` с JSON-телом | `InvalidCredentialsError` |
| Другой HTTP `4xx` или `state != 0` с ошибками полей | `HeleketValidationError` |
| Другая ошибка API | `HeleketAPIError` |
| В успешном ответе нет поля `result` | `HeleketAPIError` |
| JSON-тело не объект (`[]`, `null`, ...) при статусе ниже `400` | `ClientDecodeError` |
| Другое тело, которое не удалось декодировать или валидировать | `ClientDecodeError` |

Для не-JSON ответов с HTTP `4xx`/`5xx` текст тела используется как сообщение
`HeleketAPIError`. Для валидного JSON-тела, которое не является объектом, исключение
по-прежнему определяется статусом: при статусе ниже `400` выбрасывается
`ClientDecodeError`, при HTTP `401` — `InvalidCredentialsError`, при HTTP `5xx` —
`HeleketServerError`, а при остальных `4xx` — `HeleketAPIError`.

### Полный пример

Полная реализация `HttpxSession`, включая подпись, сериализацию query-параметров, валидацию
ответа и преобразование ошибок, находится в
[`examples/httpx_session.py`](https://github.com/SuperFeda/aioheleket/blob/master/examples/httpx_session.py).
Перед запуском установите `httpx`:

```shell
pip install "httpx>=0.27"
```

`httpx` не входит в зависимости `aioheleket`. Пример игнорирует
`SessionConfig.ttl_dns_cache`, потому что в httpx нет настройки TTL DNS-кэша, а
`connector_limit_per_host` сопоставляется с `max_keepalive_connections`.

??? example "HttpxSession (компактная реализация)"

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
        """Транспорт Heleket на базе ``httpx.AsyncClient``."""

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

Используйте её как любую другую сессию:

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

### Чек-лист реализации

- `send_request()` возвращает экземпляр `method.__returning__`.
- Подпись вычисляется по тому же JSON-телу, которое отправляется.
- Path-поля попадают в URL, query-поля — в query-строку, остальные — в тело.
- Значения `UUID` и `datetime` сериализуются с `mode="json"`.
- Ошибки используют исключения из `aioheleket.exceptions`.
- `close()` можно вызывать повторно.
- Сессия не используется в разных event loop.
