"""اختبارات بوت سلة وواتساب، بلا أي اتصال حقيقي:

    python3 -m pytest tests/test_salla_bot.py -q
"""
import hashlib
import hmac
import json

import pytest
from fastapi.testclient import TestClient

from salla_bot import replies, salla, whatsapp
from salla_bot.app import create_app
from salla_bot.config import Settings
from salla_bot.db import Order

SECRET = "salla-test-secret"
WA_SECRET = "meta-app-secret"
PHONE_ID = "111222333"
CUSTOMER = "966501234567"


@pytest.fixture
def env(tmp_path):
    settings = Settings(
        salla_webhook_secret=SECRET, wa_verify_token="verify-me", wa_app_secret=WA_SECRET,
        wa_phone_number_id=PHONE_ID, db_path=str(tmp_path / "bot.sqlite3"), dry_run=True,
    )
    app = create_app(settings)
    return TestClient(app), app.state.wa


def salla_post(client, event, data, merchant=1001, secret=SECRET):
    raw = json.dumps({"event": event, "merchant": merchant, "data": data}).encode()
    sig = hmac.new(secret.encode(), raw, hashlib.sha256).hexdigest()
    return client.post("/webhooks/salla", content=raw, headers={
        "Content-Type": "application/json",
        "X-Salla-Security-Strategy": "Signature",
        "X-Salla-Signature": sig,
    })


def wa_post(client, text, sender=CUSTOMER):
    payload = {"entry": [{"changes": [{"value": {
        "metadata": {"phone_number_id": PHONE_ID},
        "contacts": [{"wa_id": sender, "profile": {"name": "سارة"}}],
        "messages": [{"from": sender, "id": "wamid.1", "type": "text", "text": {"body": text}}],
    }}]}]}
    raw = json.dumps(payload).encode()
    sig = "sha256=" + hmac.new(WA_SECRET.encode(), raw, hashlib.sha256).hexdigest()
    return client.post("/webhooks/whatsapp", content=raw, headers={
        "Content-Type": "application/json", "X-Hub-Signature-256": sig})


def install(client):
    r = salla_post(client, "app.store.authorize",
                   {"access_token": "tok", "refresh_token": "ref", "expires": 1999999999})
    assert r.json()["action"] == "store_authorized"


def order_data(status="under_review", order_id=555, ref=7788991):
    return {
        "id": order_id, "reference_id": ref,
        "status": {"name": "قيد المراجعة", "slug": status},
        "customer": {"first_name": "سارة", "mobile": "501234567", "mobile_code": "+966"},
        "amounts": {"total": {"amount": 199, "currency": "SAR"}},
    }


# ── التحقق من التوقيع ──

def test_salla_rejects_bad_signature(env):
    client, _ = env
    assert salla_post(client, "order.created", order_data(), secret="wrong").status_code == 401


def test_salla_token_strategy():
    headers = {"X-Salla-Security-Strategy": "Token", "Authorization": "Bearer abc"}
    assert salla.verify_signature(b"{}", headers, "abc")
    assert not salla.verify_signature(b"{}", headers, "xyz")


def test_whatsapp_rejects_bad_signature(env):
    client, _ = env
    r = client.post("/webhooks/whatsapp", content=b"{}",
                    headers={"X-Hub-Signature-256": "sha256=00"})
    assert r.status_code == 401


def test_whatsapp_verify_handshake(env):
    client, _ = env
    ok = client.get("/webhooks/whatsapp", params={
        "hub.mode": "subscribe", "hub.verify_token": "verify-me", "hub.challenge": "42"})
    assert ok.status_code == 200 and ok.text == "42"
    bad = client.get("/webhooks/whatsapp", params={
        "hub.mode": "subscribe", "hub.verify_token": "nope", "hub.challenge": "42"})
    assert bad.status_code == 403


# ── إشعارات الطلبات ──

def test_order_from_unknown_store_is_ignored(env):
    client, wa = env
    assert salla_post(client, "order.created", order_data()).json()["action"] == "ignored_unknown_store"
    assert wa.outbox == []


def test_order_status_notifies_customer_once(env):
    client, wa = env
    install(client)
    assert salla_post(client, "order.created", order_data()).json()["action"] == "customer_notified"
    # سلة قد تعيد إرسال نفس الحدث: لا نزعج العميل مرتين
    assert salla_post(client, "order.updated", order_data()).json()["action"] == "already_notified"
    assert len(wa.outbox) == 1
    msg = wa.outbox[0]
    assert msg["to"] == CUSTOMER and msg["type"] == "template"
    params = [p["text"] for p in msg["template"]["components"][0]["parameters"]]
    assert params == ["سارة", "7788991", "قيد المراجعة"]


def test_status_update_with_nested_order(env):
    client, wa = env
    install(client)
    salla_post(client, "order.created", order_data())
    nested = {"order": {"id": 555, "status": {"name": "تم الشحن", "slug": "shipped"}}}
    assert salla_post(client, "order.status.updated", nested).json()["action"] == "customer_notified"
    # رقم العميل محفوظ من الحدث الأول
    assert wa.outbox[-1]["to"] == CUSTOMER


def test_payment_pending_is_not_notified(env):
    client, wa = env
    install(client)
    assert salla_post(client, "order.created", order_data("payment_pending")).json()["action"] == "order_saved"
    assert wa.outbox == []


def test_abandoned_cart_reminder_once(env):
    client, wa = env
    install(client)
    cart = {"id": 9, "customer": {"name": "خالد", "mobile": "0551112222"},
            "checkout_url": "https://store.example/checkout/9", "total": {"amount": 300, "currency": "SAR"}}
    assert salla_post(client, "abandoned.cart", cart).json()["action"] == "cart_reminder_sent"
    assert salla_post(client, "abandoned.cart", cart).json()["action"] == "already_notified"
    assert wa.outbox[0]["to"] == "966551112222"


def test_uninstall_removes_store(env):
    client, wa = env
    install(client)
    salla_post(client, "app.uninstalled", {})
    assert salla_post(client, "order.created", order_data()).json()["action"] == "ignored_unknown_store"


# ── ردود العملاء ──

def test_customer_asks_where_is_my_order(env):
    client, wa = env
    install(client)
    salla_post(client, "order.created", order_data("in_progress"))
    wa.outbox.clear()
    assert wa_post(client, "السلام عليكم وين طلبي؟").json()["handled"] == 1
    body = wa.outbox[0]["text"]["body"]
    assert "7788991" in body and "قيد المراجعة" in body


def test_customer_sends_order_number_in_arabic_digits(env):
    client, wa = env
    install(client)
    salla_post(client, "order.created", order_data())
    wa.outbox.clear()
    wa_post(client, "طلب رقم ٧٧٨٨٩٩١", sender="966599999999")
    assert "7788991" in wa.outbox[0]["text"]["body"]


def test_unknown_order_number(env):
    client, wa = env
    install(client)
    wa_post(client, "12345678")
    assert "ما لقيت طلب برقم 12345678" in wa.outbox[0]["text"]["body"]


def test_faq_and_menu_and_human(env):
    client, wa = env
    install(client)
    wa_post(client, "كم مدة التوصيل؟")
    wa_post(client, "مرحبا")
    wa_post(client, "ابي اكلم موظف")
    shipping, menu, human = (m["text"]["body"] for m in wa.outbox)
    assert "التوصيل" in shipping
    assert "أقدر أساعدك" in menu
    assert "فريق المتجر" in human


def test_store_custom_faq_wins(env):
    client, wa = env
    install(client)
    salla_post(client, "app.settings.updated", {"settings": {"faq": [
        {"key": "sizes", "keywords": ["مقاس", "مقاسات"], "answer": "المقاسات من S إلى XXL"}]}})
    wa_post(client, "وش المقاسات المتوفرة")
    assert wa.outbox[0]["text"]["body"] == "المقاسات من S إلى XXL"


# ── وحدات صغيرة ──

@pytest.mark.parametrize("mobile,code,expected", [
    ("501234567", "+966", "966501234567"),
    ("0501234567", "", "966501234567"),
    ("00966501234567", "", "966501234567"),
    ("+966 50 123 4567", "", "966501234567"),
    ("", "+966", ""),
])
def test_normalize_phone(mobile, code, expected):
    assert salla.normalize_phone(mobile, code) == expected


def test_parse_incoming_ignores_status_updates():
    payload = {"entry": [{"changes": [{"value": {"statuses": [{"status": "delivered"}]}}]}]}
    assert whatsapp.parse_incoming(payload) == []


def test_order_status_text_has_tracking_link():
    order = Order(merchant_id="1", order_id="5", reference_id="77", status_slug="shipped",
                  tracking_url="https://track.example/77")
    text = replies.order_status_text(order)
    assert "تم الشحن" in text and "https://track.example/77" in text
