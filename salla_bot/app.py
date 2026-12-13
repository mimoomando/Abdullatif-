"""الخادم: يستقبل أحداث سلة ورسائل واتساب، ويرد عليها.

التشغيل:
    uvicorn salla_bot.app:create_app --factory --host 0.0.0.0 --port 8000
"""
from __future__ import annotations

import json
import logging
import time
from typing import Any

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import PlainTextResponse

from . import replies, salla, whatsapp
from .config import Settings
from .db import Database, Store

log = logging.getLogger("salla_bot")

ORDER_EVENTS = {"order.created", "order.updated", "order.status.updated"}


def create_app(settings: Settings | None = None,
               wa_client: whatsapp.WhatsAppClient | None = None) -> FastAPI:
    settings = settings or Settings.from_env()
    db = Database(settings.db_path)
    wa = wa_client or whatsapp.WhatsAppClient(
        access_token=settings.wa_access_token,
        phone_number_id=settings.wa_phone_number_id,
        api_version=settings.wa_api_version,
        dry_run=settings.dry_run,
    )

    app = FastAPI(title="Salla WhatsApp Bot")
    app.state.db = db
    app.state.wa = wa
    app.state.settings = settings

    @app.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    # ─────────────── سلة ───────────────
    @app.post("/webhooks/salla")
    async def salla_webhook(request: Request) -> dict[str, Any]:
        raw = await request.body()
        if not salla.verify_signature(raw, request.headers, settings.salla_webhook_secret):
            raise HTTPException(status_code=401, detail="invalid signature")
        try:
            body = json.loads(raw)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail="invalid json") from exc

        event = str(body.get("event", ""))
        merchant_id = str(body.get("merchant", ""))
        data = body.get("data") or {}
        if not merchant_id:
            raise HTTPException(status_code=400, detail="missing merchant")

        if event == "app.store.authorize":
            db.upsert_store(Store(
                merchant_id=merchant_id,
                access_token=str(data.get("access_token", "")),
                refresh_token=str(data.get("refresh_token", "")),
                token_expires=int(data.get("expires") or 0),
                wa_phone_number_id=settings.wa_phone_number_id,
            ))
            return {"ok": True, "action": "store_authorized"}

        if event == "app.uninstalled":
            db.delete_store(merchant_id)
            return {"ok": True, "action": "store_removed"}

        store = db.get_store(merchant_id)
        if store is None:
            # متجر لم يثبّت التطبيق (أو لم يصلنا حدث التفويض بعد)
            return {"ok": True, "action": "ignored_unknown_store"}

        if event == "app.settings.updated":
            new_settings = data.get("settings")
            if isinstance(new_settings, dict):
                db.set_store_settings(merchant_id, {**(store.settings or {}), **new_settings})
            return {"ok": True, "action": "settings_updated"}

        if event in ORDER_EVENTS:
            return await _handle_order(store, data)

        if event == "abandoned.cart":
            return await _handle_abandoned_cart(store, data)

        return {"ok": True, "action": "ignored_event"}

    async def _handle_order(store: Store, data: dict[str, Any]) -> dict[str, Any]:
        order = salla.parse_order(store.merchant_id, data)
        if order is None:
            return {"ok": True, "action": "ignored_no_order"}
        db.upsert_order(order)
        order = db.get_order(store.merchant_id, order.order_id) or order

        if not order.customer_phone or order.status_slug not in settings.notify_statuses:
            return {"ok": True, "action": "order_saved"}
        # إشعار واحد فقط لكل حالة، حتى لو أعادت سلة إرسال الحدث
        ref = f"{order.order_id}:{order.status_slug}"
        if not db.mark_notified(store.merchant_id, "order_status", ref):
            return {"ok": True, "action": "already_notified"}
        try:
            await wa.send_template(
                order.customer_phone, settings.wa_template_order_update,
                settings.wa_template_language, replies.order_update_params(order),
                phone_number_id=store.wa_phone_number_id)
        except Exception:
            db.unmark_notified(store.merchant_id, "order_status", ref)  # نعيد المحاولة لاحقاً
            log.exception("failed to send order update for %s", ref)
            raise HTTPException(status_code=502, detail="whatsapp send failed")
        return {"ok": True, "action": "customer_notified"}

    async def _handle_abandoned_cart(store: Store, data: dict[str, Any]) -> dict[str, Any]:
        if (store.settings or {}).get("abandoned_cart_enabled", True) is False:
            return {"ok": True, "action": "abandoned_cart_disabled"}
        cart = salla.parse_abandoned_cart(data)
        if cart is None:
            return {"ok": True, "action": "ignored_no_cart"}
        if not db.mark_notified(store.merchant_id, "abandoned_cart", cart.cart_id):
            return {"ok": True, "action": "already_notified"}
        try:
            await wa.send_template(
                cart.customer_phone, settings.wa_template_abandoned_cart,
                settings.wa_template_language,
                [cart.customer_name or "عميلنا العزيز", cart.checkout_url],
                phone_number_id=store.wa_phone_number_id)
        except Exception:
            db.unmark_notified(store.merchant_id, "abandoned_cart", cart.cart_id)
            log.exception("failed to send abandoned cart reminder %s", cart.cart_id)
            raise HTTPException(status_code=502, detail="whatsapp send failed")
        return {"ok": True, "action": "cart_reminder_sent"}

    # ─────────────── واتساب ───────────────
    @app.get("/webhooks/whatsapp")
    async def whatsapp_verify(request: Request) -> PlainTextResponse:
        """المصافحة الأولى: Meta تتأكد أن الرابط لنا."""
        q = request.query_params
        if (q.get("hub.mode") == "subscribe" and settings.wa_verify_token
                and q.get("hub.verify_token") == settings.wa_verify_token):
            return PlainTextResponse(q.get("hub.challenge", ""))
        raise HTTPException(status_code=403, detail="verification failed")

    @app.post("/webhooks/whatsapp")
    async def whatsapp_webhook(request: Request) -> dict[str, Any]:
        raw = await request.body()
        if settings.wa_app_secret and not whatsapp.verify_signature(
                raw, request.headers.get("x-hub-signature-256", ""), settings.wa_app_secret):
            raise HTTPException(status_code=401, detail="invalid signature")
        try:
            payload = json.loads(raw)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail="invalid json") from exc

        handled = 0
        for msg in whatsapp.parse_incoming(payload):
            if not msg.text.strip():
                continue
            store = db.store_for_wa_number(msg.phone_number_id)
            if store is None:
                log.warning("no store for WhatsApp number %s", msg.phone_number_id)
                continue
            reply = replies.build_reply(
                text=msg.text,
                customer_phone=msg.sender,
                store_name=store.name,
                store_settings=store.settings,
                find_by_reference=lambda ref, m=store.merchant_id: db.find_order_by_reference(m, ref),
                latest_for_phone=lambda phone, m=store.merchant_id: db.latest_order_for_phone(m, phone),
            )
            await wa.send_text(msg.sender, reply.text, phone_number_id=msg.phone_number_id)
            log.info("replied %s to %s at %s", reply.intent, msg.sender, int(time.time()))
            handled += 1
        return {"ok": True, "handled": handled}

    return app

