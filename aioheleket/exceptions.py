from dataclasses import dataclass, field
from typing import Optional

from aioheleket.types.aliases import JsonObject


@dataclass(eq=False)
class HeleketError(Exception):
    message: str
    status_code: Optional[int] = None
    method: Optional[str] = None

    def __str__(self) -> str:
        parts = [self.message]

        if self.status_code is not None:
            parts.append(f"status_code={self.status_code}")
        if self.method is not None:
            parts.append(f"method={self.method}")

        return "; ".join(parts)


@dataclass(eq=False)
class AioheleketError(HeleketError):
    json_response: Optional[JsonObject] = None

    def __str__(self) -> str:
        msg = super().__str__()
        if self.json_response is not None:
            msg = f"{msg}; response={self.json_response}"
        return msg


@dataclass(eq=False)
class InvalidCredentialsError(HeleketError):
    pass


@dataclass(eq=False)
class HeleketServerError(HeleketError):
    pass


@dataclass(eq=False)
class HeleketValidationError(HeleketError):
    errors: JsonObject = field(default_factory=dict)

    def __str__(self) -> str:
        return f"{super().__str__()}; errors={self.errors}"


@dataclass(eq=False)
class NetworkError(HeleketError):
    exc: Optional[Exception] = None

    def __str__(self) -> str:
        if self.exc is None:
            return super().__str__()
        return f"{super().__str__()}: {self.exc!r}"