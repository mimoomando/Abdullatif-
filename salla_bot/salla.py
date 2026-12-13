"""استقبال أحداث سلة (Webhooks): التحقق من التوقيع، وقراءة بيانات الطلب والسلة المتروكة.

نقرأ البيانات بمرونة لأن شكلها قد يختلف قليلاً بين الأحداث
(مثلاً order.status.updated قد يضع الطلب داخل data.order).
"""
from __future__ import annotations

import hashlib
import hmac
import re
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from .db import Order


def verify_signature(raw_body: bytes, headers: Mapping[str, str], secret: str) -> bool:
    """يتحقق أن الطلب قادم من سلة فعلاً.

    سلة تدعم طريقتين يحددهما الهيدر X-Salla-Security-Strategy:
    - Signature: توقيع HMAC-SHA256 لمحتوى الطلب في الهيدر X-Salla-Signature
    - Token: السر نفسه في الهيدر Authorization
    """
    if not secret:
        return False
    lower = {k.lower(): v for k, v in headers.items()}
    strategy = lower.get("x-salla-security-strategy", "Signature").strip().lower()
    if strategy == "token":
        token = lower.get("authorization", "").removeprefix("Bearer ").strip()
        return hmac.compare_digest(token, secret)
    received = lower.get("x-salla-signature", "").strip().lower()
    expected = hmac.new(secret.encode(), raw_body, hashlib.sha256).hexdigest()
    return bool(received) and hmac.compare_digest(received, expected)


def normalize_phone(mobile: Any, mobile_code: Any = "") -> str:
    """يحوّل الرقم لصيغة دولية أرقام فقط، مثل 966501234567 (كما يرسلها واتساب)."""
    digits = re.sub(r"\D", "", str(mobile or ""))
    code = re.sub(r"\D", "", str(mobile_code or ""))
    if not digits:
        return ""
    if digits.startswith("00"):
        return digits[2:]
    if code and not digits.startswith(code):
        return code + digits.lstrip("0")
    if digits.startswith("05") and len(digits) == 10:  # رقم سعودي محلي
        return "966" + digits[1:]
    return digits


def _text(value: Any) -> str:
    return "" if value is None else str(value)


def _status(raw: Any) -> tuple[str, str]:
    """يعيد (slug, الاسم المعروض) لحالة الطلب."""
    if isinstance(raw, Mapping):
        slug = _text(raw.get("slug"))
        custom = raw.get("customized")
        name = _text(custom.get("name")) if isinstance(custom, Mapping) else ""
        return slug, name or _text(raw.get("name"))
    return _text(raw), _text(raw)


def _customer(raw: Any) -> tuple[str, str]:
    """يعيد (الاسم, رقم الجوال الدولي)."""
    if not isinstance(raw, Mapping):
        return "", ""
    name = _text(raw.get("first_name") or raw.get("name")).strip()
    phone = normalize_phone(raw.get("mobile") or raw.get("phone"), raw.get("mobile_code"))
    return name, phone


def _amount(raw: Any) -> tuple[str, str]:
    if isinstance(raw, Mapping):
        return _text(raw.get("amount")), _text(raw.get("currency"))
    return _text(raw), ""


def parse_order(merchant_id: str, data: Mapping[str, Any]) -> Order | None:
    """يقرأ بيانات الطلب من حدث order.* بأي من شكليه."""
    order = data.get("order") if isinstance(data.get("order"), Mapping) else data
    order_id = _text(order.get("id") or data.get("order_id"))
    if not order_id:
        return None
    slug, status_name = _status(order.get("status") or data.get("status"))
    name, phone = _customer(order.get("customer"))
    amounts = order.get("amounts")
    total_raw = amounts.get("total") if isinstance(amounts, Mapping) else order.get("total")
    total, currency = _amount(total_raw)
    if not currency:
        currency = _text(order.get("currency"))
    tracking = ""
    shipping = order.get("shipping")
    if isinstance(shipping, Mapping):
        shipment = shipping.get("shipment")
        if isinstance(shipment, Mapping):
            tracking = _text(shipment.get("tracking_link"))
    urls = order.get("urls")
    if not tracking and isinstance(urls, Mapping):
        tracking = _text(urls.get("customer"))
    return Order(
        merchant_id=merchant_id, order_id=order_id,
        reference_id=_text(order.get("reference_id")),
        status_slug=slug, status_name=status_name,
        customer_name=name, customer_phone=phone,
        total=total, currency=currency, tracking_url=tracking,
    )


@dataclass
class AbandonedCart:
    cart_id: str
    customer_name: str
    customer_phone: str
    checkout_url: str
    total: str
    currency: str


def parse_abandoned_cart(data: Mapping[str, Any]) -> AbandonedCart | None:
    cart_id = _text(data.get("id"))
    name, phone = _customer(data.get("customer"))
    if not cart_id or not phone:
        return None
    total, currency = _amount(data.get("total"))
    return AbandonedCart(
        cart_id=cart_id, customer_name=name, customer_phone=phone,
        checkout_url=_text(data.get("checkout_url")), total=total, currency=currency,
    )
