from dataclasses import dataclass, field
from typing import Optional

from aioheleket.types.aliases import JsonObject


@dataclass(eq=False)
class HeleketError(Exception):
    message: str
    status_code: Optional[int] = None
    method: Optional[str] = None
    json_response: Optional[JsonObject] = None
    validation_errors: Optional[JsonObject] = field(default_factory=dict)

    def __str__(self) -> str:
        parts = [self.message]

        if self.status_code is not None:
            parts.append(f"status_code={self.status_code}")
        if self.method is not None:
            parts.append(f"method={self.method}")
        if self.json_response is not None:
            parts.append(f"response={self.json_response}")
        if self.validation_errors is not None:
            parts.append(f"errors={self.validation_errors}")

        return "; ".join(parts)


@dataclass(eq=False)
class AioheleketError(HeleketError):
    pass


@dataclass(eq=False)
class InvalidCredentialsError(HeleketError):
    pass


@dataclass(eq=False)
class HeleketServerError(HeleketError):
    pass


@dataclass(eq=False)
class HeleketValidationError(HeleketError):
    pass


@dataclass(eq=False)
class NetworkError(HeleketError):
    exc: Optional[Exception] = None

    def __str__(self) -> str:
        if self.exc is None:
            return super().__str__()
        return f"{super().__str__()}: {self.exc!r}"

