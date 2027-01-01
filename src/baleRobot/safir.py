"""Safir v3 uses separate business credentials and never retries sends."""

from __future__ import annotations

import re
from typing import Any

import httpx

from ._portal import EventLoopThread
from ._serializers import to_upload
from ._transport import Backend, select_transport
from .errors import BaleError


class SafirError(BaleError):
    def __init__(self, status: int, codes: tuple[int, ...] = ()) -> None:
        self.status = status
        self.codes = codes
        super().__init__(f"Safir HTTP {status}, error codes {codes}")


class AsyncSafirClient:
    def __init__(
        self,
        access_key: str,
        bot_id: int,
        *,
        backend: Backend = "httpx",
        transport: httpx.AsyncBaseTransport | None = None,
        timeout: float = 30,
    ) -> None:
        if not access_key:
            raise ValueError("Missing Safir access key")
        self.bot_id = bot_id
        self._http = httpx.AsyncClient(
            base_url="https://safir.bale.ai/api/v3/",
            headers={"api-access-key": access_key},
            transport=select_transport(backend, transport),
            timeout=timeout,
        )

    async def _post(self, path: str, key: str, **kwargs: Any) -> str:
        response = await self._http.post(path, **kwargs)
        try:
            data = response.json()
        except ValueError:
            raise SafirError(response.status_code) from None
        if not isinstance(data, dict):
            raise SafirError(response.status_code)
        errors = data.get("error_data") or []
        if errors or not response.is_success or not data.get(key):
            codes = tuple(
                e["code"] for e in errors if isinstance(e, dict) and isinstance(e.get("code"), int)
            )
            raise SafirError(response.status_code, codes)
        return str(data[key])

    async def upload_file(self, file: Any) -> str:
        return await self._post(
            "upload_file", "file_id", files={"file": to_upload(file).as_httpx_files()}
        )

    async def send(
        self,
        phone_number: str,
        *,
        text: str | None = None,
        file_id: str | None = None,
        copy_text: str | None = None,
        reply_markup: dict[str, Any] | None = None,
        otp: str | None = None,
        template_id: str | None = None,
        text_fields: dict[str, str] | None = None,
        is_secure: bool = False,
        request_id: str | None = None,
    ) -> str:
        """Send one normal, OTP or template message. Persist request_id before sending."""
        phone = phone_number.removeprefix("+")
        if not re.fullmatch(r"98[0-9]{10}", phone):
            raise ValueError("Expected 98 and ten digits")
        message = {
            k: v
            for k, v in {
                "text": text,
                "file_id": file_id,
                "copy_text": copy_text,
                "reply_markup": reply_markup,
            }.items()
            if v is not None
        }
        if sum((bool(message), otp is not None, template_id is not None)) != 1:
            raise ValueError("Provide exactly one message type")
        if text_fields is not None and not template_id:
            raise ValueError("Missing template ID")
        data: dict[str, Any] = {}
        if otp is not None:
            if not re.fullmatch("[0-9]+", otp):
                raise ValueError("Expected numeric OTP")
            data["otp_message"] = {"otp": otp}
        elif template_id is not None:
            if not template_id:
                raise ValueError("Empty template ID")
            data["template_message"] = {
                "template_id": template_id,
                "text_fields": text_fields or {},
            }
        else:
            if not (text or file_id):
                raise ValueError("Expected text or file_id")
            data["message"] = message
        if is_secure:
            data["is_secure"] = True
        payload = {"phone_number": phone, "bot_id": self.bot_id, "message_data": data}
        if request_id is not None:
            payload["request_id"] = request_id
        return await self._post("send_message", "message_id", json=payload)

    async def aclose(self) -> None:
        await self._http.aclose()

    async def __aenter__(self) -> AsyncSafirClient:
        return self

    async def __aexit__(self, *exc: Any) -> None:
        await self.aclose()


class SafirClient:
    def __init__(self, access_key: str, bot_id: int, **kwargs: Any) -> None:
        self._client = AsyncSafirClient(access_key, bot_id, **kwargs)
        self._portal = EventLoopThread(name="baleRobot-Safir")
        self._closed = False

    def send(self, phone_number: str, **kwargs: Any) -> str:
        if self._closed:
            raise RuntimeError("Closed client")
        return self._portal.run(self._client.send(phone_number, **kwargs))

    def upload_file(self, file: Any) -> str:
        if self._closed:
            raise RuntimeError("Closed client")
        return self._portal.run(self._client.upload_file(file))

    def close(self) -> None:
        if self._closed:
            return
        self._closed = True
        try:
            self._portal.run(self._client.aclose())
        finally:
            self._portal.close()

    def __enter__(self) -> SafirClient:
        return self

    def __exit__(self, *exc: Any) -> None:
        self.close()
