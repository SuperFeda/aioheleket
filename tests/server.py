"""A local HTTP server that records requests exactly as they arrive."""

from __future__ import annotations

import json
from typing import Any, Dict, List, Optional

from aiohttp import web


class RecordingServer:
    """
    Answer every route with a canned Heleket success envelope.

    Asserting against ``aiohttp`` call arguments tests our intent. This server
    tests the bytes that actually left the process, including URL escaping and
    the JSON body used for signing.
    """

    def __init__(self, result: Any) -> None:
        self._result = result
        self.requests: List[Dict[str, Any]] = []
        self._runner: Optional[web.AppRunner] = None
        self.url = ""

    async def __aenter__(self) -> RecordingServer:
        app = web.Application()
        app.router.add_route("*", "/{tail:.*}", self._handle)
        self._runner = web.AppRunner(app)
        await self._runner.setup()
        site = web.TCPSite(self._runner, "127.0.0.1", 0)
        await site.start()
        port = self._runner.addresses[0][1]
        self.url = f"http://127.0.0.1:{port}"
        return self

    async def __aexit__(self, *exc_info: object) -> None:
        if self._runner is not None:
            await self._runner.cleanup()

    async def _handle(self, request: web.Request) -> web.Response:
        raw_body = await request.text()
        self.requests.append(
            {
                "method": request.method,
                "path": request.path,
                "raw_path": request.raw_path,
                "query": dict(request.query),
                "headers": dict(request.headers),
                "body": json.loads(raw_body) if raw_body else None,
                "body_text": raw_body,
            }
        )
        return web.json_response({"state": 0, "result": self._result})
