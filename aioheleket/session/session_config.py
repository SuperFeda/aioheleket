"""Configuration for the default aiohttp session."""

from importlib.metadata import PackageNotFoundError, version
from typing import Dict, Optional

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, model_validator


def _get_aioheleket_user_agent() -> str:
    """Build the default ``User-Agent`` header value."""
    try:
        package_version = version("aioheleket")
    except PackageNotFoundError:
        package_version = "dev"
    return f"aioheleket/{package_version}"


class SessionConfig(BaseModel):
    """
    Connection, timeout and header settings for ``AiohttpSession``.

    Attributes:
        timeout_s: Total request timeout in seconds.
        connector_limit: Total number of connections in the pool.
        connector_limit_per_host: Maximum number of connections per host.
        ttl_dns_cache: DNS cache TTL in seconds.
        proxy_url: Proxy server URL.
        verify_ssl: Whether to verify SSL certificates.
        user_agent: ``User-Agent`` header for all requests.
        custom_headers: Additional HTTP headers.
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    timeout_s: float = Field(default=20.0, gt=0)
    connector_limit: int = Field(default=10, ge=1)
    connector_limit_per_host: int = Field(default=5, ge=1)
    ttl_dns_cache: int = Field(default=300, ge=0)
    proxy_url: Optional[HttpUrl] = Field(default=None)
    verify_ssl: bool = Field(default=True)
    user_agent: str = Field(default=_get_aioheleket_user_agent())
    custom_headers: Dict[str, str] = Field(default_factory=dict)

    @model_validator(mode="after")
    def validate_limits(self) -> "SessionConfig":
        if self.connector_limit_per_host > self.connector_limit:
            raise ValueError("connector_limit_per_host cannot exceed connector_limit")
        return self
