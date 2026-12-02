from typing import Annotated

from pydantic import Field, StringConstraints

OrderID = Annotated[str, Field(pattern=r"^[a-zA-Z0-9_-]+$")]
Amount = Annotated[str, StringConstraints(pattern=r"^\d+(\.\d+)?$")]
