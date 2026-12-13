"""عرض تجريبي: يشغّل البوت كاملاً بلا سلة حقيقية ولا واتساب حقيقي، ويطبع ما كان سيُرسل.

    python3 -m salla_bot.demo
"""
from __future__ import annotations

import hashlib
import hmac
import json
import tempfile

from fastapi.testclient import TestClient

from .app import create_app
from .config import Settings

SECRET = "demo-secret"
PHONE_ID = "demo-number"
CUSTOMER = "966501234567"


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        settings = Settings(salla_webhook_secret=SECRET, wa_phone_number_id=PHONE_ID,
                            db_path=f"{tmp}/demo.sqlite3", dry_run=True)
        app = create_app(settings)
        client, wa = TestClient(app), app.state.wa

        def salla_event(event: str, data: dict) -> None:
            raw = json.dumps({"event": event, "merchant": 42, "data": data}).encode()
            sig = hmac.new(SECRET.encode(), raw, hashlib.sha256).hexdigest()
            client.post("/webhooks/salla", content=raw, headers={"X-Salla-Signature": sig})

        def customer_says(text: str) -> None:
            print(f"\n👤 العميل: {text}")
            client.post("/webhooks/whatsapp", json={"entry": [{"changes": [{"value": {
                "metadata": {"phone_number_id": PHONE_ID},
                "messages": [{"from": CUSTOMER, "type": "text", "text": {"body": text}}],
            }}]}]})
            print("🤖 البوت:", wa.outbox[-1]["text"]["body"].replace("\n", "\n         "))

        def show_template(title: str) -> None:
            msg = wa.outbox[-1]
            params = [p["text"] for p in msg["template"]["components"][0]["parameters"]]
            print(f"\n📤 {title} → {msg['to']}: قالب «{msg['template']['name']}» بالقيم {params}")

        print("═══ 1) التاجر يثبّت التطبيق في متجره على سلة ═══")
        salla_event("app.store.authorize", {"access_token": "demo", "refresh_token": "demo"})
        app.state.db.set_store_settings("42", {"faq": [
            {"key": "sizes", "keywords": ["مقاس", "مقاسات"],
             "answer": "العبايات متوفرة بمقاسات 52 إلى 60، وجدول المقاسات في صفحة كل منتج 📏"}]})
        print("✅ تم ربط المتجر")

        print("\n═══ 2) عميلة تطلب عباية ═══")
        order = {"id": 1, "reference_id": 4471203, "status": {"slug": "under_review", "name": "قيد المراجعة"},
                 "customer": {"first_name": "نورة", "mobile": "501234567", "mobile_code": "+966"}}
        salla_event("order.created", order)
        show_template("إشعار تلقائي للعميلة")

        print("\n═══ 3) التاجر يغيّر الحالة إلى «تم الشحن» ═══")
        salla_event("order.status.updated", {"order": {
            "id": 1, "status": {"slug": "shipped", "name": "تم الشحن"},
            "shipping": {"shipment": {"tracking_link": "https://track.example/4471203"}}}})
        show_template("إشعار تلقائي للعميلة")

        print("\n═══ 4) العميلة تراسل المتجر في واتساب ═══")
        customer_says("السلام عليكم")
        customer_says("وين طلبي؟")
        customer_says("وش المقاسات المتوفرة؟")
        customer_says("كم مدة التوصيل")
        customer_says("ابي اكلم موظف")

        print("\n═══ 5) عميل ترك سلته بدون ما يكمل الشراء ═══")
        salla_event("abandoned.cart", {"id": 77, "customer": {"name": "خالد", "mobile": "0551112222"},
                                       "checkout_url": "https://store.example/cart/77"})
        show_template("تذكير بالسلة المتروكة")


if __name__ == "__main__":
    main()
