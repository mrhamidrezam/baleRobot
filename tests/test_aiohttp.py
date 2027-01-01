"""Exercise the actual optional transport over loopback, without a Bale account."""

import contextlib
import gzip
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import httpx
import pytest

import baleRobot as b

pytest.importorskip("aiohttp")


@pytest.fixture
def endpoint():
    calls = []

    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def do_POST(self):
            body = self.rfile.read(int(self.headers.get("Content-Length", "0")))
            calls.append((self.path, self.client_address, body, self.headers))
            name = self.path.split("/")[-1]
            status = 200
            value = {"ok": True, "result": {"id": 42}}
            if name == "sendPhoto":
                value["result"] = {"message_id": 10}
            if name == "getUpdates":
                value["result"] = [{"update_id": 5}]
            if name == "slow":
                time.sleep(0.12)
            if name == "fail" or name == "refundTransaction":
                status = 503
                value = {"ok": False, "error_code": 503, "description": "offline"}
            if name == "send_message":
                value = {"message_id": "s1"}
            data = gzip.compress(json.dumps(value).encode())
            with contextlib.suppress(OSError):
                self.send_response(status)
                self.send_header("Content-Encoding", "gzip")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

        def do_GET(self):
            self.send_response(200)
            self.send_header("Content-Length", "8")
            self.end_headers()
            self.wfile.write(b"abcdefgh")

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, args=(0.02,), daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}", calls
    finally:
        server.shutdown()
        server.server_close()
        thread.join()


@pytest.mark.anyio
async def test_backend(endpoint):
    url, calls = endpoint
    async with b.AsyncBaleClient(
        "fake",
        base_url=url,
        backend="aiohttp",
        headers={"X-Test": "1"},
        retry_backoff=0,
        max_retries=1,
    ) as bot:
        assert (await bot.get_me()).id == 42
        assert (await bot.get_updates(timeout=1))[0].update_id == 5
        assert calls[0][1] == calls[1][1]
        assert json.loads(calls[1][2]) == {"timeout": 1}
        assert calls[0][3]["X-Test"] == "1"
        result = await bot.send_photo(
            1, b.InputFile(b"image-data", filename="x.jpg"), caption="سلام"
        )
        assert result.message_id == 10
        assert b"image-data" in calls[-1][2] and "سلام".encode() in calls[-1][2]
        assert calls[-1][3]["Content-Type"].startswith("multipart/form-data")
        assert await bot.set_my_profile_photo(b.InputFile(b"xyz", filename="p.jpg"))
        assert b"attach://file_0" in calls[-1][2]
        with pytest.raises(b.ServerError):
            await bot.refund_transaction(1, "id")
        assert sum(c[0].endswith("refundTransaction") for c in calls) == 1
        with pytest.raises(b.ServerError):
            await bot._request("fail")
        assert sum(c[0].endswith("fail") for c in calls) == 2
        session = bot.http._transport._session
    assert session.closed


def test_sync_and_download(endpoint):
    url, _ = endpoint
    with b.BaleClient("fake", base_url=url, backend="aiohttp") as bot:
        assert bot.get_me().id == 42
        file = b.File(file_path="test")
        assert list(bot.stream_file(file, chunk_size=4)) == [b"abcd", b"efgh"]
        assert bot.download_file(file) == b"abcdefgh"


@pytest.mark.anyio
async def test_timeout_and_safir(endpoint):
    url, calls = endpoint
    async with b.AsyncBaleClient("fake", base_url=url, backend="aiohttp", timeout=0.03) as bot:
        with pytest.raises(b.TimedOut):
            await bot.call("slow")
    async with b.AsyncSafirClient("demo", 1, backend="aiohttp") as client:
        client._http.base_url = url + "/api/v3/"
        assert await client.send("989000000000", text="demo") == "s1"
        assert calls[-1][3]["api-access-key"] == "demo"


def test_conflicting_transport():
    with pytest.raises(ValueError):
        b.AsyncBaleClient("test", backend="unknown")
    with pytest.raises(ValueError):
        b.AsyncBaleClient("test", backend="aiohttp", transport=httpx.MockTransport(lambda r: None))
