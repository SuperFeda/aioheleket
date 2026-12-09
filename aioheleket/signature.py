import base64
import hashlib
from typing import Union


def create_signature(body: Union[bytes, str], api_key: str) -> str:
    """
    Build the MD5 signature from the base64 payload and API key.

    Args:
        api_key: API key used for signing.
        body: Serialized request payload.

    Returns:
        Hexadecimal MD5 signature.
    """
    body_bytes = body.encode("utf-8") if isinstance(body, str) else body
    encoded_body = base64.b64encode(body_bytes).decode("ascii")
    return hashlib.md5((encoded_body + api_key).encode("utf-8")).hexdigest()


__all__ = ["create_signature"]
