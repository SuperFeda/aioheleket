from abc import ABC

from aioheleket.request_builder import RequestBuilder


class BaseService(ABC):
    def __init__(self, request_builder: RequestBuilder):
        self._request_builder = request_builder
