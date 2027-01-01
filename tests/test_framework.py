import asyncio
import threading
from unittest.mock import AsyncMock

import httpx
import pytest

import baleRobot as b
from baleRobot import filters as f
from conftest import msg_ok, ok


def update(text="hello", chat=1, user=2, topic=3):
    return b.parse_update(
        {
            "update_id": 1,
            "message": {
                "text": text,
                "message_id": 9,
                "chat": {"id": chat, "type": "private"},
                "from": {"id": user},
                "message_thread_id": topic,
            },
        }
    )


@pytest.mark.parametrize(
    ("test", "expected"),
    [
        (f.private & f.user(2) & ~f.group, True),
        (f.chat(3) | f.number, False),
        (f.regex("^he") & f.text("hello"), True),
        (f.media | f.caption, False),
        (f.payment | f.new_member | f.left_member, False),
        (f.reply | f.forwarded | f.album, False),
        (f.content("text"), True),
        (f.callback("hi:"), False),
    ],
)
def test_filters(test, expected):
    assert test(update()) is expected


def test_target():
    msg = update("/start@Example سلام")
    assert f.command("help", "start", username="example")(msg)
    assert not f.command("start", username="other")(msg)
    assert msg.message.referral_payload == "سلام"


def test_unknown():
    data = {"update_id": 2, "new_event": {"future": 1}}
    u = b.parse_update(data)
    assert u.kind is None and u.unknown == {"new_event": {"future": 1}}
    assert u.to_dict() == data


@pytest.mark.anyio
async def test_nesting():
    a, c = b.Router(), b.Router()
    a.include_router(c)
    with pytest.raises(ValueError):
        c.include_router(a)
    with pytest.raises(ValueError):
        a.include_router(c)
    calls = []

    @a.middleware
    async def audit(u, call):
        calls.append("before")
        await call(u)
        calls.append("after")

    @c.middleware
    async def inner(u, call):
        calls.append("inner")
        await call(u)

    async def check(u):
        return u.message.text == "hello"

    @c.message(f.private, check)
    def handle(u):
        calls.append("handler")

    assert await a.feed(update().to_dict())
    assert calls == ["before", "inner", "handler", "after"]
    assert not await a.feed(update("no"))
    c.remove(handle)
    assert not await a.feed(update())


def test_sync_errors():
    router = b.Router()
    log = []

    @router.on_error
    def error(u, exc):
        log.append(type(exc))

    @router.middleware
    def middleware(u, call):
        log.append("start")
        call(u)

    @router.command("hello", "hi")
    def fail(u):
        raise ValueError

    router.dispatch_sync(update("/hi"))
    assert log == ["start", ValueError]


class RedisDouble:
    def __init__(self):
        self.data = {}

    def hgetall(self, key):
        return self.data.get(key, {})

    def hset(self, key, mapping):
        self.data.setdefault(key, {}).update({k.encode(): v.encode() for k, v in mapping.items()})

    def delete(self, key):
        self.data.pop(key, None)


@pytest.mark.anyio
@pytest.mark.parametrize("kind", ["memory", "sqlite", "redis"])
async def test_dialogue(kind, tmp_path):
    path = tmp_path / "db.sqlite"
    store = {
        "memory": b.MemoryStorage,
        "sqlite": lambda: b.SQLiteStorage(path),
        "redis": lambda: b.RedisStorage(RedisDouble()),
    }[kind]()
    r = b.Router(storage=store, namespace="shop")
    u = update()
    s = r.state_for(u)
    await s.aset_state("ask", name="علی")
    await s.aupdate_data(count=2)
    assert await s.aget_data() == {"name": "علی", "count": 2}
    if kind == "sqlite":
        assert (
            b.Router(storage=b.SQLiteStorage(path), namespace="shop").state_for(u).get_state()
            == "ask"
        )
    for other in [update(user=4), update(topic=7), update(chat=5)]:
        assert r.state_for(other).get_state() is None
    assert b.Router(storage=store, namespace="other").state_for(u).get_state() is None
    events = []

    @r.at_state("ask", f.text())
    def reply(u):
        events.append(u.message.text)

    await r(u)
    r.dispatch_sync(u)
    await s.aclear()
    assert not await r.feed(u)
    assert s.get_data() == {} and events == ["hello", "hello"]


@pytest.mark.anyio
async def test_concurrent_groups():
    router = b.Router()
    stop = asyncio.Event()
    ready = asyncio.Event()
    log = []

    @router.on_startup
    def start():
        log.append("start")

    @router.on_connect
    def connect():
        log.append("up")

    @router.on_shutdown
    async def end():
        log.append("end")

    @router.message()
    async def handle(u):
        if u.message.text == "1":
            await ready.wait()
        if u.message.text == "2":
            ready.set()
        log.append(u.message.text)
        stop.set()

    client = AsyncMock()
    client.get_updates.return_value = [update("1"), update("3"), update("2", chat=2)]
    await asyncio.wait_for(b.run_polling(client, router, stop_event=stop, concurrency=2), 3)
    assert log == ["start", "up", "2", "1", "3", "end"]


def test_sync_hooks(fake_api):
    fake_api.add("getUpdates", ok([update().to_dict()]))
    stop = threading.Event()
    router = b.Router()
    log = []
    router.on_startup(lambda: log.append(1))
    router.on_connect(lambda: log.append(2))
    router.on_shutdown(lambda: log.append(3))
    router.message()(lambda u: stop.set())
    with fake_api.sync_client() as client:
        b.run_polling_sync(client, router, stop_event=stop)
    assert log == [1, 2, 3]


@pytest.mark.anyio
async def test_webhook():
    seen = []
    app = b.WebhookApp(seen.append, path="/hook", max_bytes=512)
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="https://test"
    ) as c:
        assert (await c.post("/other")).status_code == 404
        assert (await c.get("/hook")).status_code == 405
        assert (await c.post("/hook", content="x" * 513)).status_code == 413
        assert (await c.post("/hook", json={})).status_code == 400
        assert (await c.post("/hook", json=update().to_dict())).status_code == 200
    assert seen == [update()]


def test_context(fake_api):
    fake_api.add("sendMessage", msg_ok())
    fake_api.add("sendPhoto", msg_ok())
    fake_api.add(
        "getChatMember", ok({"status": "creator"}), ok({"status": "restricted", "is_member": False})
    )
    with fake_api.sync_client() as client:
        ctx = client.bind(update())
        ctx.reply("hi")
        assert fake_api.json_body() == {
            "chat_id": 1,
            "text": "hi",
            "reply_to_message_id": 9,
            "message_thread_id": 3,
        }
        ctx.reply_media("photo", "id")
        assert fake_api.json_body()["message_thread_id"] == 3
        ctx.pin()
        ctx.delete()
        assert client.is_admin(1, 2)
        assert not client.is_joined(1, 3)
        assert len(client.send_long_message(1, "123456", limit=3)) == 2
        with pytest.raises(ValueError):
            ctx.answer_callback()
        q = client.bind(b.Update(callback_query=b.CallbackQuery(id="x")))
        q.answer_callback(text="ok")
        assert fake_api.json_body() == {"callback_query_id": "x", "text": "ok"}


def test_stream_action(fake_api):
    fake_api.add("resource", httpx.Response(200, content=b"abcdefgh"))
    with fake_api.sync_client() as client, client.action(1):
        assert list(client.stream_file(b.File(file_path="resource"), chunk_size=3)) == [
            b"abc",
            b"def",
            b"gh",
        ]
    assert fake_api.calls[0].url.path.endswith("/sendChatAction")


@pytest.mark.anyio
async def test_limit(fake_api):
    limiter = AsyncMock()
    async with fake_api.client(limiter=limiter) as client:
        await client.send_chat_action(1, "typing")
    limiter.acquire.assert_awaited_once()
    with pytest.raises(ValueError):
        b.RateLimiter(0)
    rate = b.RateLimiter(1000)
    await asyncio.gather(rate.acquire(), rate.acquire())


def test_models():
    assert b.User(first_name="A", last_name="B").full_name == "A B"
    assert b.Message(photo=[b.PhotoSize("x", width=3, height=2), b.PhotoSize("y")]).file_id == "x"


@pytest.mark.parametrize("value", ["", "a b سلام", "a\nb\nc", "12345678", "💚💚💚💚"])
def test_split(value):
    chunks = b.split_text(value, 3)
    assert all(0 < len(chunk) <= 3 for chunk in chunks)
    assert "".join(chunks) == value


def test_keyboard_and_album():
    data = b.CallbackData("shop", "id", "title")
    packed = data.pack(id=1, title="الف:ب")
    assert data.unpack(packed) == {"id": "1", "title": "الف:ب"}
    with pytest.raises(ValueError):
        data.unpack("bad:1:2")
    with pytest.raises(ValueError):
        data.pack(id=2, title="a" * 100)
    kb = (
        b.InlineKeyboardBuilder()
        .button("Buy", callback_data=packed)
        .button("Info", url="https://ble.ir")
        .adjust(2)
        .build()
    )
    assert len(kb.inline_keyboard[0]) == 2
    assert b.ReplyKeyboardBuilder().row("x", "y").adjust(1).build().keyboard == [["x"], ["y"]]
    album = b.MediaGroupBuilder().photo("a").video("b").build()
    assert [i.type for i in album] == ["photo", "video"]


def test_links():
    links = b.links
    assert links.decode_payload(links.encode_payload("سلام")) == "سلام"
    assert links.start_link("@bot", "a b") == "https://ble.ir/bot?start=a%20b"
    assert links.group_link("bot").endswith("?startgroup")
    assert links.invite_link("foo").endswith("/join/foo")
    assert links.message_link(2, 3, 4).endswith("/post/2/3/4")
    assert links.mini_app_link("bot", "test", mode="compact").endswith(
        "?startapp=test&mode=compact"
    )
    assert links.share_link("https://a", "x y").endswith("&text=x%20y")
    with pytest.raises(ValueError):
        links.bot_link("a/b")


def test_extensions(fake_api):
    fake_api.add("getStickerSet", ok({"name": "animals", "stickers": [{"file_id": "x"}]}))
    fake_api.add("futureMethod", ok({"id": 1}))
    with fake_api.sync_client() as bot:
        assert bot.get_sticker_set("animals").stickers[0].file_id == "x"
        assert bot.call("futureMethod", enabled=False) == {"id": 1}
        assert fake_api.json_body() == {"enabled": False}
        assert bot.restrict_chat_member(1, 2, {"can_send_messages": False})
        assert bot.invite_user(1, 3)
        with pytest.raises(ValueError):
            bot.call("../path")


def test_private_errors(fake_api):
    def failure():
        raise httpx.ReadTimeout("secret-token in request URL")

    fake_api.add("getMe", failure)
    with fake_api.sync_client() as bot, pytest.raises(b.TimedOut) as exc:
        bot.get_me()
    assert "secret-token" not in str(exc.value)


@pytest.mark.anyio
async def test_reconnect():
    router = b.Router()
    stop = asyncio.Event()
    log = []
    router.on_connect(lambda: log.append("online"))
    router.on_disconnect(lambda exc: log.append("offline"))
    router.message()(lambda u: stop.set())
    client = AsyncMock()
    client.get_updates.side_effect = [[], b.NetworkError("offline"), [update()]]
    await b.run_polling(client, router, stop_event=stop, network_backoff=0)
    assert log == ["online", "offline", "online"]


@pytest.mark.anyio
async def test_bot(fake_api):
    fake_api.add("getUpdates", ok([update("/start").to_dict(), update().to_dict()]))
    fake_api.add("sendMessage", msg_ok())
    app = b.Bot("test", transport=fake_api.transport())

    @app.on_command("start")
    async def start(ctx):
        await ctx.reply("Hi")

    @app.on_message(f.private)
    def stop(ctx):
        app.stop()

    await asyncio.wait_for(app.start(), timeout=3)
    assert app.client.http.is_closed
    assert fake_api.json_body()["text"] == "Hi"


@pytest.mark.anyio
async def test_no_automatic_extension_retry(fake_api):
    from conftest import fail

    fake_api.add("futureMethod", fail(503, "unavailable"))
    async with fake_api.client(auto_retry=True, retry_backoff=0) as bot:
        with pytest.raises(b.ServerError):
            await bot.call("futureMethod")
    assert len(fake_api.calls) == 1
