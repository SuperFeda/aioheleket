"""Reusable constrained field types for API request models."""

from typing import Annotated

from pydantic import Field, StringConstraints

#: Order identifier: letters, digits, underscores and dashes only.
OrderID = Annotated[str, Field(pattern=r"^[a-zA-Z0-9_-]+$")]
#: Decimal amount encoded as a string, e.g. ``"10.28"``.
Amount = Annotated[str, StringConstraints(pattern=r"^\d+(\.\d+)?$")]
