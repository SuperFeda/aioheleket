"""Shared base class for the Heleket service objects."""

from aioheleket.request_builder import RequestBuilder


class BaseService:
    """Base class for services that expose Heleket API endpoints."""

    def __init__(self, request_builder: RequestBuilder):
        self._request_builder = request_builder
