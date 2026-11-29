from typing import Annotated

from pydantic import Field, HttpUrl, StringConstraints

OrderID128 = Annotated[str, Field(min_length=1, max_length=128, pattern=r"^[a-zA-Z0-9_-]+$")]
OrderID100 = Annotated[str, Field(min_length=1, max_length=100, pattern=r"^[a-zA-Z0-9_-]+$")]
OrderID32 = Annotated[str, Field(min_length=1, max_length=32, pattern=r"^[a-zA-Z0-9_-]+$")]
HttpUrl255 = Annotated[HttpUrl, Field(min_length=6, max_length=255)]
Amount = Annotated[str, StringConstraints(pattern=r"^\d+(\.\d+)?$")]
