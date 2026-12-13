"""تخزين بسيط بـ SQLite: المتاجر، والطلبات، وسجل الإشعارات المرسلة."""
from __future__ import annotations

import json
import sqlite3
import time
from dataclasses import dataclass
from typing import Any

SCHEMA = """
CREATE TABLE IF NOT EXISTS stores (
    merchant_id      TEXT PRIMARY KEY,
    name             TEXT NOT NULL DEFAULT '',
    access_token     TEXT NOT NULL DEFAULT '',
    refresh_token    TEXT NOT NULL DEFAULT '',
    token_expires    INTEGER NOT NULL DEFAULT 0,
    wa_phone_number_id TEXT NOT NULL DEFAULT '',
    settings_json    TEXT NOT NULL DEFAULT '{}',
    installed_at     INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS orders (
    merchant_id    TEXT NOT NULL,
    order_id       TEXT NOT NULL,
    reference_id   TEXT NOT NULL DEFAULT '',
    status_slug    TEXT NOT NULL DEFAULT '',
    status_name    TEXT NOT NULL DEFAULT '',
    customer_name  TEXT NOT NULL DEFAULT '',
    customer_phone TEXT NOT NULL DEFAULT '',
    total          TEXT NOT NULL DEFAULT '',
    currency       TEXT NOT NULL DEFAULT '',
    tracking_url   TEXT NOT NULL DEFAULT '',
    updated_at     INTEGER NOT NULL,
    PRIMARY KEY (merchant_id, order_id)
);
CREATE INDEX IF NOT EXISTS orders_by_phone ON orders (merchant_id, customer_phone);
CREATE TABLE IF NOT EXISTS notifications (
    merchant_id TEXT NOT NULL,
    kind        TEXT NOT NULL,
    ref         TEXT NOT NULL,
    sent_at     INTEGER NOT NULL,
    PRIMARY KEY (merchant_id, kind, ref)
);
"""


@dataclass
class Store:
    merchant_id: str
    name: str = ""
    access_token: str = ""
    refresh_token: str = ""
    token_expires: int = 0
    wa_phone_number_id: str = ""
    settings: dict[str, Any] | None = None


@dataclass
class Order:
    merchant_id: str
    order_id: str
    reference_id: str = ""
    status_slug: str = ""
    status_name: str = ""
    customer_name: str = ""
    customer_phone: str = ""
    total: str = ""
    currency: str = ""
    tracking_url: str = ""


class Database:
    def __init__(self, path: str):
        self.conn = sqlite3.connect(path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.conn.executescript(SCHEMA)
        self.conn.commit()

    # ── المتاجر ──
    def upsert_store(self, store: Store) -> None:
        self.conn.execute(
            """INSERT INTO stores (merchant_id, name, access_token, refresh_token,
                   token_expires, wa_phone_number_id, settings_json, installed_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)
               ON CONFLICT(merchant_id) DO UPDATE SET
                   name = CASE WHEN excluded.name != '' THEN excluded.name ELSE stores.name END,
                   access_token = excluded.access_token,
                   refresh_token = excluded.refresh_token,
                   token_expires = excluded.token_expires""",
            (store.merchant_id, store.name, store.access_token, store.refresh_token,
             store.token_expires, store.wa_phone_number_id,
             json.dumps(store.settings or {}, ensure_ascii=False), int(time.time())),
        )
        self.conn.commit()

    def get_store(self, merchant_id: str) -> Store | None:
        row = self.conn.execute(
            "SELECT * FROM stores WHERE merchant_id = ?", (merchant_id,)).fetchone()
        return self._store(row) if row else None

    def store_for_wa_number(self, phone_number_id: str) -> Store | None:
        """المتجر المرتبط برقم الواتساب. إن وُجد متجر واحد فقط فهو المقصود."""
        row = self.conn.execute(
            "SELECT * FROM stores WHERE wa_phone_number_id = ?", (phone_number_id,)).fetchone()
        if row:
            return self._store(row)
        rows = self.conn.execute("SELECT * FROM stores").fetchall()
        return self._store(rows[0]) if len(rows) == 1 else None

    def set_store_settings(self, merchant_id: str, settings: dict[str, Any],
                           wa_phone_number_id: str | None = None) -> None:
        self.conn.execute(
            "UPDATE stores SET settings_json = ? WHERE merchant_id = ?",
            (json.dumps(settings, ensure_ascii=False), merchant_id))
        if wa_phone_number_id is not None:
            self.conn.execute(
                "UPDATE stores SET wa_phone_number_id = ? WHERE merchant_id = ?",
                (wa_phone_number_id, merchant_id))
        self.conn.commit()

    def delete_store(self, merchant_id: str) -> None:
        for table in ("stores", "orders", "notifications"):
            self.conn.execute(f"DELETE FROM {table} WHERE merchant_id = ?", (merchant_id,))
        self.conn.commit()

    @staticmethod
    def _store(row: sqlite3.Row) -> Store:
        return Store(
            merchant_id=row["merchant_id"], name=row["name"],
            access_token=row["access_token"], refresh_token=row["refresh_token"],
            token_expires=row["token_expires"], wa_phone_number_id=row["wa_phone_number_id"],
            settings=json.loads(row["settings_json"] or "{}"),
        )

    # ── الطلبات ──
    def get_order(self, merchant_id: str, order_id: str) -> Order | None:
        row = self.conn.execute(
            "SELECT * FROM orders WHERE merchant_id = ? AND order_id = ?",
            (merchant_id, order_id)).fetchone()
        return self._order(row) if row else None

    def upsert_order(self, order: Order) -> None:
        self.conn.execute(
            """INSERT INTO orders (merchant_id, order_id, reference_id, status_slug,
                   status_name, customer_name, customer_phone, total, currency,
                   tracking_url, updated_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
               ON CONFLICT(merchant_id, order_id) DO UPDATE SET
                   reference_id = COALESCE(NULLIF(excluded.reference_id, ''), orders.reference_id),
                   status_slug = COALESCE(NULLIF(excluded.status_slug, ''), orders.status_slug),
                   status_name = COALESCE(NULLIF(excluded.status_name, ''), orders.status_name),
                   customer_name = COALESCE(NULLIF(excluded.customer_name, ''), orders.customer_name),
                   customer_phone = COALESCE(NULLIF(excluded.customer_phone, ''), orders.customer_phone),
                   total = COALESCE(NULLIF(excluded.total, ''), orders.total),
                   currency = COALESCE(NULLIF(excluded.currency, ''), orders.currency),
                   tracking_url = COALESCE(NULLIF(excluded.tracking_url, ''), orders.tracking_url),
                   updated_at = excluded.updated_at""",
            (order.merchant_id, order.order_id, order.reference_id, order.status_slug,
             order.status_name, order.customer_name, order.customer_phone, order.total,
             order.currency, order.tracking_url, int(time.time())),
        )
        self.conn.commit()

    def find_order_by_reference(self, merchant_id: str, reference: str) -> Order | None:
        row = self.conn.execute(
            "SELECT * FROM orders WHERE merchant_id = ? AND (reference_id = ? OR order_id = ?)",
            (merchant_id, reference, reference)).fetchone()
        return self._order(row) if row else None

    def latest_order_for_phone(self, merchant_id: str, phone: str) -> Order | None:
        row = self.conn.execute(
            """SELECT * FROM orders WHERE merchant_id = ? AND customer_phone = ?
               ORDER BY updated_at DESC, rowid DESC LIMIT 1""",
            (merchant_id, phone)).fetchone()
        return self._order(row) if row else None

    @staticmethod
    def _order(row: sqlite3.Row) -> Order:
        return Order(**{k: row[k] for k in Order.__dataclass_fields__})

    # ── منع تكرار الإشعارات ──
    def mark_notified(self, merchant_id: str, kind: str, ref: str) -> bool:
        """يسجّل الإشعار. يعيد False إن كان قد أُرسل من قبل."""
        cur = self.conn.execute(
            "INSERT OR IGNORE INTO notifications VALUES (?, ?, ?, ?)",
            (merchant_id, kind, ref, int(time.time())))
        self.conn.commit()
        return cur.rowcount == 1

    def unmark_notified(self, merchant_id: str, kind: str, ref: str) -> None:
        self.conn.execute(
            "DELETE FROM notifications WHERE merchant_id = ? AND kind = ? AND ref = ?",
            (merchant_id, kind, ref))
        self.conn.commit()
