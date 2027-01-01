import json

import httpx
import pytest

import baleRobot as b


@pytest.mark.parametrize(
    ("params", "key"),
    [
        ({"text": "test"}, "message"),
        ({"file_id": "1", "text": "caption"}, "message"),
        ({"otp": "001234"}, "otp_message"),
        ({"template_id": "id", "text_fields": {"a": "hello"}}, "template_message"),
    ],
)
def test_send(params, key):
    def handler(request):
        assert request.url.path == "/api/v3/send_message"
        assert request.headers["api-access-key"] == "key"
        data = json.loads(request.content)
        assert data["request_id"] == "unique"
        assert data["bot_id"] == 123
        assert data["message_data"][key] == params
        return httpx.Response(200, json={"message_id": "sent", "error_data": None})

    with b.SafirClient("key", 123, transport=httpx.MockTransport(handler)) as c:
        assert c.send("989000000000", request_id="unique", **params) == "sent"


@pytest.mark.anyio
async def test_safir_failures():
    def handler(request):
        if request.url.path.endswith("upload_file"):
            assert b'name="file"' in request.content
            return httpx.Response(200, json={"file_id": "a"})
        return httpx.Response(200, json={"error_data": [{"code": 42, "phone_number": "secret"}]})

    async with b.AsyncSafirClient("key", 100, transport=httpx.MockTransport(handler)) as c:
        assert await c.upload_file(b.InputFile(b"test", filename="x.jpg")) == "a"
        for params in [{"otp": "x"}, {"otp": "123", "text": "oops"}, {}]:
            with pytest.raises(ValueError):
                await c.send("989000000000", **params)
        with pytest.raises(b.SafirError) as err:
            await c.send("989000000000", text="hello")
        assert err.value.codes == (42,) and "secret" not in str(err.value)
