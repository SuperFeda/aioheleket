from dataclasses import dataclass
from typing import Optional

from aioheleket.typings.aliases import JsonObject


@dataclass(eq=False)
class HeleketAPIError(Exception):
    message: str
    status_code: Optional[int] = None
    method: Optional[str] = None
    json_response: Optional[JsonObject] = None
    errors: Optional[JsonObject] = None

    def __str__(self) -> str:
        parts = [self.message]

        if self.status_code is not None:
            parts.append(f"status_code={self.status_code}")
        if self.method is not None:
            parts.append(f"method={self.method}")
        if self.json_response is not None:
            parts.append(f"response={self.json_response}")
        if self.errors is not None:
            parts.append(f"errors={self.errors}")

        return "; ".join(parts)


@dataclass(eq=False)
class HeleketServerError(HeleketAPIError):
    pass


@dataclass(eq=False)
class HeleketValidationError(HeleketAPIError):
    pass


@dataclass(eq=False)
class ClientDecodeError(HeleketAPIError):
    pass


@dataclass(eq=False)
class NetworkError(HeleketAPIError):
    pass
