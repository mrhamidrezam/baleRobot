"""Optional aiohttp connection pool behind the existing HTTPX request interface."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator
from contextlib import contextmanager
from typing import TYPE_CHECKING, Literal

import httpx

if TYPE_CHECKING:
    import aiohttp

Backend = Literal["httpx", "aiohttp"]


def select_transport(
    backend: Backend,
    transport: httpx.AsyncBaseTransport | None,
    client: httpx.AsyncClient | None = None,
) -> httpx.AsyncBaseTransport | None:
    if backend == "httpx":
        return transport
    if backend != "aiohttp":
        raise ValueError("backend must be 'httpx' or 'aiohttp'")
    if transport is not None or client is not None:
        raise ValueError("backend='aiohttp' cannot be combined with transport or httpx_client")
    return AiohttpTransport()


@contextmanager
def _translate(request: httpx.Request):
    import aiohttp

    try:
        yield
    except (asyncio.TimeoutError, TimeoutError) as exc:
        raise httpx.TimeoutException("aiohttp request timed out", request=request) from exc
    except (aiohttp.ClientError, OSError) as exc:
        raise httpx.NetworkError("aiohttp request failed", request=request) from exc


class _ResponseStream(httpx.AsyncByteStream):
    def __init__(self, response: aiohttp.ClientResponse, request: httpx.Request) -> None:
        self.response = response
        self.request = request

    async def __aiter__(self) -> AsyncIterator[bytes]:
        with _translate(self.request):
            async for chunk in self.response.content.iter_chunked(65536):
                yield chunk

    async def aclose(self) -> None:
        self.response.release()


class AiohttpTransport(httpx.AsyncBaseTransport):
    def __init__(self) -> None:
        try:
            import aiohttp
        except ImportError as exc:
            raise ImportError(
                'Install the optional backend with pip install "baleRobot[aiohttp]"'
            ) from exc
        self._aiohttp = aiohttp
        self._session: aiohttp.ClientSession | None = None

    async def handle_async_request(self, request: httpx.Request) -> httpx.Response:
        from yarl import URL

        # Lazily create the pool on the sync portal's loop or the caller's async loop.
        if self._session is None:
            self._session = self._aiohttp.ClientSession(
                auto_decompress=False,
                cookie_jar=self._aiohttp.DummyCookieJar(),
                skip_auto_headers={"Content-Type", "User-Agent", "Accept-Encoding"},
            )
        limits = request.extensions.get("timeout", {})
        timeout = self._aiohttp.ClientTimeout(
            total=None,
            sock_connect=limits.get("connect"),
            connect=limits.get("pool"),
            sock_read=limits.get("read"),
        )
        # HTTPX owns multipart encoding, cookies, redirects and response decompression.
        body = await request.aread()
        headers = [
            (key, val)
            for key, val in request.headers.multi_items()
            if key.lower() != "transfer-encoding"
        ]
        with _translate(request):
            raw = await self._session.request(
                request.method,
                URL(str(request.url), encoded=True),
                headers=headers,
                data=body or None,
                timeout=timeout,
                allow_redirects=False,
            )
        try:
            return httpx.Response(
                raw.status, headers=raw.raw_headers, stream=_ResponseStream(raw, request)
            )
        except BaseException:
            raw.close()
            raise

    async def aclose(self) -> None:
        if self._session is not None:
            await self._session.close()
