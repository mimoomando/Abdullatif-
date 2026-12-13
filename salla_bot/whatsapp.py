"""الإرسال والاستقبال عبر واتساب (Meta Cloud API)."""
from __future__ import annotations

import hashlib
import hmac
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

import httpx


def verify_signature(raw_body: bytes, header_value: str, app_secret: str) -> bool:
    """يتحقق من الهيدر X-Hub-Signature-256 الذي ترسله Meta مع كل رسالة واردة."""
    if not app_secret or not header_value.startswith("sha256="):
        return False
    expected = hmac.new(app_secret.encode(), raw_body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(header_value.removeprefix("sha256=").lower(), expected)


@dataclass
class IncomingMessage:
    phone_number_id: str   # رقم المتجر الذي استلم الرسالة
    sender: str            # رقم العميل، صيغة دولية بلا +
    sender_name: str
    text: str
    message_id: str


def parse_incoming(payload: Mapping[str, Any]) -> list[IncomingMessage]:
    """يستخرج الرسائل النصية من إشعار Meta (ويتجاهل إشعارات الحالة مثل delivered)."""
    found: list[IncomingMessage] = []
    for entry in payload.get("entry") or []:
        for change in entry.get("changes") or []:
            value = change.get("value") or {}
            phone_number_id = str((value.get("metadata") or {}).get("phone_number_id", ""))
            names = {c.get("wa_id"): (c.get("profile") or {}).get("name", "")
                     for c in value.get("contacts") or []}
            for msg in value.get("messages") or []:
                if msg.get("type") == "text":
                    text = (msg.get("text") or {}).get("body", "")
                elif msg.get("type") == "button":
                    text = (msg.get("button") or {}).get("text", "")
                else:
                    text = ""
                sender = str(msg.get("from", ""))
                found.append(IncomingMessage(
                    phone_number_id=phone_number_id, sender=sender,
                    sender_name=names.get(sender, ""), text=text,
                    message_id=str(msg.get("id", "")),
                ))
    return found


class WhatsAppClient:
    """يرسل الرسائل. في وضع التجربة (dry_run) يحفظها في outbox فقط."""

    def __init__(self, access_token: str, phone_number_id: str,
                 api_version: str = "v23.0", dry_run: bool = False,
                 http: httpx.AsyncClient | None = None):
        self.access_token = access_token
        self.phone_number_id = phone_number_id
        self.api_version = api_version
        self.dry_run = dry_run
        self.outbox: list[dict[str, Any]] = []
        self._http = http

    async def send_text(self, to: str, body: str, phone_number_id: str = "") -> dict[str, Any]:
        return await self._send(phone_number_id, {
            "messaging_product": "whatsapp",
            "to": to,
            "type": "text",
            "text": {"preview_url": True, "body": body},
        })

    async def send_template(self, to: str, name: str, language: str,
                            params: list[str], phone_number_id: str = "") -> dict[str, Any]:
        """قوالب الرسائل تُستعمل حين يبدأ المتجر المحادثة (خارج نافذة 24 ساعة)."""
        return await self._send(phone_number_id, {
            "messaging_product": "whatsapp",
            "to": to,
            "type": "template",
            "template": {
                "name": name,
                "language": {"code": language},
                "components": [{
                    "type": "body",
                    "parameters": [{"type": "text", "text": p} for p in params],
                }],
            },
        })

    async def _send(self, phone_number_id: str, message: dict[str, Any]) -> dict[str, Any]:
        sender_id = phone_number_id or self.phone_number_id
        if self.dry_run:
            self.outbox.append({"from": sender_id, **message})
            return {"dry_run": True}
        url = f"https://graph.facebook.com/{self.api_version}/{sender_id}/messages"
        headers = {"Authorization": f"Bearer {self.access_token}"}
        if self._http is not None:
            resp = await self._http.post(url, json=message, headers=headers)
        else:
            async with httpx.AsyncClient(timeout=15) as http:
                resp = await http.post(url, json=message, headers=headers)
        resp.raise_for_status()
        return resp.json()
