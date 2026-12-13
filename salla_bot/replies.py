"""فهم رسالة العميل وتجهيز الرد بالعربي.

البوت هنا مخصّص لخدمة عملاء المتجر فقط (حالة الطلب، الأسئلة المتكررة،
التحويل لموظف)، وليس مساعداً عاماً. هذا ما تسمح به سياسة واتساب للأعمال.
"""
from __future__ import annotations

import re
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from typing import Any

from .db import Order

# نصوص حالات الطلب في سلة
STATUS_TEXT = {
    "payment_pending": "بانتظار الدفع 💳",
    "under_review": "قيد المراجعة 🔎",
    "in_progress": "قيد التجهيز 📦",
    "completed": "تم التنفيذ ✅",
    "shipped": "تم الشحن 🚚",
    "delivering": "جاري التوصيل 🛵",
    "delivered": "تم التوصيل 🎉",
    "canceled": "ملغي ❌",
    "restoring": "قيد الاسترجاع ↩️",
    "restored": "تم الاسترجاع ↩️",
}

# أسئلة متكررة افتراضية. التاجر يكتب أجوبته الخاصة في إعدادات متجره.
DEFAULT_FAQ = [
    {"key": "shipping", "keywords": ["شحن", "توصيل", "يوصل", "توصل", "مده", "كم يوم"],
     "answer": "مدة التوصيل عادةً من 2 إلى 5 أيام عمل حسب مدينتك 🚚"},
    {"key": "payment", "keywords": ["دفع", "ادفع", "تحويل", "مدى", "تابي", "تمارا", "ابل باي"],
     "answer": "طرق الدفع المتاحة تظهر لك في صفحة إتمام الطلب في المتجر 💳"},
    {"key": "returns", "keywords": ["استرجاع", "استبدال", "ارجاع", "رجع", "ابدل"],
     "answer": "تقدر تطلب الاستبدال أو الاسترجاع حسب سياسة المتجر الموضحة في الموقع ↩️"},
]

ORDER_WORDS = ["طلب", "طلبي", "طلبيتي", "الطلب", "وين", "متي", "شحنتي", "تتبع", "تتبيع", "رقم الطلب"]
HUMAN_WORDS = ["موظف", "شخص", "انسان", "خدمه العملاء", "ابي اكلم", "اكلم احد"]
GREETING_WORDS = ["السلام", "مرحبا", "هلا", "اهلا", "صباح", "مساء", "hi", "hello"]

_TASHKEEL = re.compile(r"[ً-ْـ]")


def normalize(text: str) -> str:
    """توحيد الكتابة العربية: إزالة التشكيل، وتوحيد الألف والياء والتاء المربوطة."""
    t = _TASHKEEL.sub("", text.lower())
    t = re.sub("[إأآا]", "ا", t)
    t = t.replace("ى", "ي").replace("ة", "ه")
    t = t.translate(str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789"))
    return t


def _has_any(text: str, words: list[str]) -> bool:
    return any(normalize(w) in text for w in words)


def extract_reference(text: str) -> str:
    """رقم طلب مكتوب في الرسالة (5 أرقام فأكثر)."""
    match = re.search(r"\d{5,}", normalize(text))
    return match.group(0) if match else ""


@dataclass
class Reply:
    intent: str
    text: str


def order_status_text(order: Order) -> str:
    status = order.status_name or STATUS_TEXT.get(order.status_slug, order.status_slug)
    ref = order.reference_id or order.order_id
    lines = [f"طلبك رقم {ref}", f"الحالة: {status}"]
    if order.tracking_url:
        lines.append(f"للتتبع: {order.tracking_url}")
    return "\n".join(lines)


def build_reply(
    text: str,
    customer_phone: str,
    store_name: str,
    store_settings: Mapping[str, Any] | None,
    find_by_reference: Callable[[str], Order | None],
    latest_for_phone: Callable[[str], Order | None],
) -> Reply:
    settings = store_settings or {}
    t = normalize(text)
    shop = store_name or "المتجر"

    if _has_any(t, HUMAN_WORDS):
        return Reply("human", settings.get(
            "human_handoff",
            "أبشر 🙏 حوّلت طلبك لفريق المتجر، وبيرد عليك أحد في أقرب وقت."))

    reference = extract_reference(text)
    if reference or _has_any(t, ORDER_WORDS):
        order = find_by_reference(reference) if reference else None
        if order is None and not reference:
            order = latest_for_phone(customer_phone)
        if order:
            return Reply("order_status", order_status_text(order))
        if reference:
            return Reply("order_not_found",
                         f"ما لقيت طلب برقم {reference} 🤔\nتأكد من الرقم، أو اكتب «موظف» للتواصل مع فريق {shop}.")
        return Reply("order_not_found",
                     "ما لقيت طلب مسجّل على رقمك 🤔\nأرسل لي رقم الطلب (موجود في رسالة تأكيد الطلب).")

    for item in list(settings.get("faq") or []) + DEFAULT_FAQ:
        if _has_any(t, item.get("keywords", [])):
            return Reply(f"faq:{item.get('key', '')}", item["answer"])

    menu = (f"أهلاً بك في {shop} 🌷\n"
            "أقدر أساعدك في:\n"
            "1️⃣ حالة طلبك: اكتب «وين طلبي» أو رقم الطلب\n"
            "2️⃣ الشحن والتوصيل\n"
            "3️⃣ طرق الدفع\n"
            "4️⃣ الاستبدال والاسترجاع\n"
            "أو اكتب «موظف» للتواصل مع فريق المتجر")
    return Reply("greeting" if _has_any(t, GREETING_WORDS) else "menu", menu)


def order_update_params(order: Order) -> list[str]:
    """قيم قالب «تحديث حالة الطلب»: {{1}} الاسم، {{2}} رقم الطلب، {{3}} الحالة."""
    status = order.status_name or STATUS_TEXT.get(order.status_slug, order.status_slug)
    return [order.customer_name or "عميلنا العزيز", order.reference_id or order.order_id, status]
