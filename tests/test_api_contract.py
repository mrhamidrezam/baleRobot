"""Offline snapshot of the method tables at https://docs.bale.ai/."""

import inspect
import re
from pathlib import Path
from typing import get_type_hints

import pytest

import baleRobot as b
from conftest import fail, ok

METHODS = {
    "getUpdates": ["offset", "limit", "timeout"],
    "setWebhook": ["url"],
    "deleteWebhook": [],
    "getWebhookInfo": [],
    "getMe": [],
    "sendMessage": ["chat_id", "text", "reply_to_message_id", "message_thread_id", "reply_markup"],
    "forwardMessage": ["chat_id", "from_chat_id", "message_id"],
    "copyMessage": ["chat_id", "from_chat_id", "message_id"],
    "sendPhoto": [
        "chat_id",
        "from_chat_id",
        "photo",
        "caption",
        "reply_to_message_id",
        "reply_markup",
        "message_thread_id",
    ],
    "sendAudio": [
        "chat_id",
        "audio",
        "caption",
        "reply_to_message_id",
        "reply_markup",
        "message_thread_id",
    ],
    "sendDocument": [
        "chat_id",
        "document",
        "caption",
        "reply_to_message_id",
        "reply_markup",
        "message_thread_id",
    ],
    "sendVideo": [
        "chat_id",
        "video",
        "caption",
        "reply_to_message_id",
        "reply_markup",
        "message_thread_id",
    ],
    "sendAnimation": [
        "chat_id",
        "animation",
        "reply_to_message_id",
        "reply_markup",
        "message_thread_id",
    ],
    "sendVoice": [
        "chat_id",
        "voice",
        "caption",
        "reply_to_message_id",
        "reply_markup",
        "message_thread_id",
    ],
    "sendMediaGroup": ["chat_id", "media", "reply_to_message_id"],
    "sendLocation": [
        "chat_id",
        "latitude",
        "longitude",
        "horizontal_accuracy",
        "reply_to_message_id",
        "reply_markup",
    ],
    "sendContact": [
        "chat_id",
        "phone_number",
        "first_name",
        "last_name",
        "reply_to_message_id",
        "reply_markup",
    ],
    "sendChatAction": ["chat_id", "action"],
    "getFile": ["file_id"],
    "answerCallbackQuery": ["callback_query_id", "text", "show_alert"],
    "askReview": ["user_id", "delay_seconds"],
    "banChatMember": ["chat_id", "user_id"],
    "unbanChatMember": ["chat_id", "user_id", "only_if_banned"],
    "promoteChatMember": [
        "chat_id",
        "user_id",
        "can_change_info",
        "can_post_messages",
        "can_edit_messages",
        "can_delete_messages",
        "can_manage_video_chats",
        "can_invite_users",
        "can_restrict_members",
    ],
    "leaveChat": ["chat_id"],
    "getChat": ["chat_id"],
    "getChatAdministrators": ["chat_id"],
    "getChatMembersCount": ["chat_id"],
    "getChatMember": ["chat_id", "user_id"],
    "pinChatMessage": ["chat_id", "message_id"],
    "unpinChatMessage": ["chat_id", "message_id"],
    "unpinAllChatMessages": ["chat_id"],
    "setChatTitle": ["chat_id", "title"],
    "setChatDescription": ["chat_id", "description"],
    "deleteChatPhoto": ["chat_id"],
    "createChatInviteLink": ["chat_id"],
    "revokeChatInviteLink": ["chat_id", "invite_link"],
    "exportChatInviteLink": ["chat_id"],
    "createForumTopic": ["chat_id", "name"],
    "editForumTopic": ["chat_id", "message_thread_id", "name"],
    "deleteForumTopic": ["chat_id", "message_thread_id"],
    "setMyCommands": ["commands"],
    "getMyCommands": [],
    "deleteMyCommands": [],
    "setMySettings": ["can_join_groups", "has_topics_enabled", "allows_users_to_create_topics"],
    "setMyName": ["name"],
    "getMyName": [],
    "setMyDescription": ["description"],
    "getMyDescription": [],
    "setMyShortDescription": ["short_description"],
    "getMyShortDescription": [],
    "setMyProfilePhoto": ["photo"],
    "removeMyProfilePhoto": [],
    "editMessageText": ["chat_id", "message_id", "text", "reply_markup"],
    "editMessageCaption": ["chat_id", "message_id", "caption", "reply_markup"],
    "editMessageReplyMarkup": ["chat_id", "message_id", "reply_markup"],
    "deleteMessage": ["chat_id", "message_id"],
    "sendSticker": ["chat_id", "sticker"],
    "uploadStickerFile": ["user_id", "sticker"],
    "createNewStickerSet": ["user_id", "name", "title", "sticker"],
    "addStickerToSet": ["user_id", "name", "sticker"],
    "sendInvoice": [
        "chat_id",
        "title",
        "description",
        "payload",
        "provider_token",
        "prices",
        "photo_url",
        "reply_to_message_id",
        "message_thread_id",
    ],
    "createInvoiceLink": ["title", "description", "payload", "provider_token", "prices"],
    "answerPreCheckoutQuery": ["pre_checkout_query_id", "ok", "error_message"],
    "inquireTransaction": ["transaction_id"],
    "refundTransaction": ["user_id", "transaction_id", "amount"],
    "refundStarPayment": ["user_id", "telegram_payment_charge_id"],
    "getWalletTransactions": ["provider_token", "page_number", "page_size", "from_date", "to_date"],
    "getWalletBalance": ["provider_token"],
    "settlement": ["provider_token", "request_id"],
    "inquireSettlement": ["provider_token", "request_id"],
    "setDailyCashout": ["provider_token", "enabled"],
}


@pytest.mark.parametrize("method", METHODS)
def test_public_api(method):
    name = re.sub("[A-Z]", lambda m: "_" + m[0].lower(), method)
    signature = inspect.signature(getattr(b.AsyncBaleClient, name))
    assert set(METHODS[method]) <= signature.parameters.keys()
    assert get_type_hints(getattr(b.AsyncBaleClient, name)) == get_type_hints(
        getattr(b.BaleClient, name)
    )
    assert signature == inspect.signature(getattr(b.BaleClient, name))


def test_docs_index():
    path = Path(__file__).parents[1] / "docs/js/app.js"
    methods = re.findall(r"bale: '([a-zA-Z]+)'", path.read_text(encoding="utf8"))
    assert sorted(methods) == sorted(METHODS)


RID = "b98d24e2-c61a-45d9-ad56-1ceab5e46896"


@pytest.mark.parametrize(
    ("endpoint", "params", "response"),
    [
        ("createForumTopic", {"chat_id": 1, "name": "A"}, {"message_thread_id": 3, "name": "A"}),
        ("editForumTopic", {"chat_id": 1, "message_thread_id": 3, "name": "B"}, True),
        ("deleteForumTopic", {"chat_id": 1, "message_thread_id": 3}, True),
        ("setMyCommands", {"commands": [{"command": "help", "description": "Help"}]}, True),
        ("getMyCommands", {}, [{"command": "help", "description": "Help"}]),
        ("deleteMyCommands", {}, True),
        ("setMySettings", {"can_join_groups": False, "has_topics_enabled": True}, True),
        ("setMyName", {"name": "bot"}, True),
        ("getMyName", {}, {"name": "bot"}),
        ("setMyDescription", {"description": ""}, True),
        ("getMyDescription", {}, {"description": "hello"}),
        ("setMyShortDescription", {"short_description": "hi"}, True),
        ("getMyShortDescription", {}, {"short_description": "hi"}),
        ("removeMyProfilePhoto", {}, True),
        ("sendSticker", {"chat_id": 1, "sticker": "file"}, {"message_id": 2, "date": 0}),
        (
            "refundTransaction",
            {"user_id": 3, "transaction_id": "t", "amount": 1000},
            {"id": "r", "user_id": 3, "amount": 1000},
        ),
        ("refundStarPayment", {"user_id": 3, "telegram_payment_charge_id": "t"}, True),
        (
            "getWalletBalance",
            {"provider_token": "p"},
            {"balance": 42, "currency": "IRR", "daily_cashout_enabled": False},
        ),
        (
            "getWalletTransactions",
            {
                "provider_token": "p",
                "page_number": 1,
                "page_size": 20,
                "from_date": 0,
                "to_date": 2,
            },
            {"records": [{"amount": 1, "transaction_type": 184, "date": 2, "creditDebit": 1}]},
        ),
        (
            "settlement",
            {"provider_token": "p", "request_id": RID},
            {"reference_id": "ref", "amount": 3, "currency": "IRR", "fee_amount": 2},
        ),
        (
            "inquireSettlement",
            {"provider_token": "p", "request_id": RID},
            {"reference_id": "ref", "amount": 3, "currency": "IRR", "status": "pending"},
        ),
        ("setDailyCashout", {"provider_token": "p", "enabled": False}, {"enabled": False}),
        ("unpinChatMessage", {"chat_id": 2, "message_id": 1}, True),
    ],
)
def test_wire(fake_api, endpoint, params, response):
    fake_api.add(endpoint, ok(response))
    name = re.sub("[A-Z]", lambda m: "_" + m[0].lower(), endpoint)
    with fake_api.sync_client(timeout=8) as client:
        result = getattr(client, name)(**params)
    assert fake_api.calls[0].url.path.endswith("/" + endpoint)
    assert fake_api.calls[0].extensions["timeout"]["read"] == 8
    assert fake_api.json_body() == params
    if isinstance(result, list):
        assert result == [b.BotCommand("help", "Help")]
    elif isinstance(result, bool):
        assert result is response
    else:
        assert result.to_dict() == response


@pytest.mark.parametrize(
    "method,args",
    [
        ("refund_transaction", (3, "t")),
        ("refund_star_payment", (3, "t")),
        ("settlement", ("p", RID)),
    ],
)
def test_no_replay(fake_api, method, args):
    endpoint = re.sub(r"_(.)", lambda m: m[1].upper(), method)
    fake_api.add(endpoint, fail(503, "unavailable"))
    with (
        fake_api.sync_client(auto_retry=True, retry_backoff=0) as client,
        pytest.raises(b.ServerError),
    ):
        getattr(client, method)(*args)
    assert len(fake_api.calls) == 1


@pytest.mark.anyio
async def test_upload_and_validation(fake_api):
    async with fake_api.client() as client:
        with pytest.raises(TypeError):
            await client.set_my_profile_photo("id")
        with pytest.raises(ValueError):
            await client.refund_transaction(1, "charge", amount=999)
        with pytest.raises(ValueError):
            await client.get_wallet_transactions("p", from_date=1)
        with pytest.raises(ValueError):
            await client.settlement("p", "invalid")
        with pytest.raises(ValueError):
            await client.set_my_commands([{"command": "/bad", "description": "bad"}])
        assert not fake_api.calls
        await client.set_my_profile_photo(b.InputFile(b"photo-data", filename="a.png"))
    request = fake_api.calls[0]
    assert request.url.path.endswith("/setMyProfilePhoto")
    assert b"attach://file_0" in request.content and b'name="file_0"' in request.content
    assert b"photo-data" in request.content and b"static" in request.content


@pytest.mark.parametrize(
    "method",
    [
        "sendMessage",
        "sendPhoto",
        "sendAudio",
        "sendVideo",
        "sendAnimation",
        "sendDocument",
        "sendVoice",
        "sendInvoice",
    ],
)
def test_thread(fake_api, method):
    fake_api.add(method, ok({"message_thread_id": 42, "forum_topic_created": {}}))
    name = re.sub("[A-Z]", lambda m: "_" + m[0].lower(), method)
    with fake_api.sync_client() as client:
        msg = getattr(client, name)(
            1,
            *(["a", "b", "c", "p", []] if method == "sendInvoice" else ["id"]),
            message_thread_id=42,
        )
    assert msg.message_thread_id == fake_api.json_body()["message_thread_id"] == 42
    assert isinstance(msg.forum_topic_created, b.ForumTopicCreated)


def test_models():
    assert b.WalletTransactions.from_dict({"records": [{}]}).records[0].credit_debit == 0
    btn = b.InlineKeyboardButton("Hello", style="danger", disabled={})
    assert btn.to_dict() == {"text": "Hello", "style": "danger", "disabled": {}}
    assert b.User.from_dict({"has_topics_enabled": True}).has_topics_enabled


@pytest.mark.anyio
async def test_router():
    router = b.Router(username="@Example")
    events = []

    @router.command("start")
    async def start(u):
        events.append(u.message.args)

    @router.message(content_type="text", chat_type="private")
    def fallback(u):
        events.append("fallback")

    @router.callback("yes")
    def button(u):
        events.append("yes")

    @router.event("edited_message")
    def edit(u):
        events.append("edited")

    for text in [" /start@example 7", "/start@other", "  "]:
        await router(b.parse_update({"message": {"text": text, "chat": {"type": "private"}}}))
    router.dispatch_sync(b.Update(edited_message=b.Message(text="/start")))
    router.dispatch_sync(b.Update(callback_query=b.CallbackQuery(data="yes")))
    with pytest.raises(TypeError):
        router.dispatch_sync(b.Update(message=b.Message(text="/start")))
    assert events == [["7"], "fallback", "fallback", "edited", "yes"]
