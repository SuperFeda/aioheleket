from importlib.metadata import PackageNotFoundError, version
from typing import Dict, Optional

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, model_validator


def _get_aioheleket_user_agent() -> str:
    try:
        package_version = version("aioheleket")
    except PackageNotFoundError:
        package_version = "dev"
    return f"aioheleket/{package_version}"


class SessionConfig(BaseModel):
    """
    Attributes:
        max_retries (int): retry count for network errors
        retry_backoff_s (float): base backoff delay (exponential)
        timeout_s (float): total request timeout
        connector_limit (int): total TCPConnector connections
        connector_limit_per_host (int): per-host connection limit
        ttl_dns_cache (int): controls the Time-To-Live of DNS cache entries when making HTTP requests
        proxy_url (str): Proxy server URL for traffic routing.
        verify_ssl (bool): Whether to verify SSL certificates (disable only for local debugging).
        user_agent (str): User-Agent header for all requests.
        custom_headers (dict[str, str]): Dictionary of additional HTTP headers.
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    max_retries: int = Field(default=2, ge=0)
    retry_backoff_s: float = Field(default=0.25, ge=0)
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
