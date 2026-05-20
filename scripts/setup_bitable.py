"""One-shot Bitable schema setup for Her Leadership Hub.

Creates all 26 fields in the configured Bitable. Idempotent: skips fields
that already exist. Run after creating an empty Bitable in Feishu and
filling FEISHU_BITABLE_APP_TOKEN + FEISHU_BITABLE_TABLE_ID in .env.

Usage:
    python scripts/setup_bitable.py             # apply
    python scripts/setup_bitable.py --dry-run   # preview only
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.config import SETTINGS  # noqa: E402

BASE = "https://open.feishu.cn/open-apis"

# Format: (name, feishu_type_int, property_dict_or_None)
FIELDS = [
    # Identity
    ("标题",          1,  None),
    ("链接",          15, None),
    ("来源",          1,  None),
    ("来源类别",       3,  {"options": [
        {"name": "research"},
        {"name": "corporate"},
        {"name": "policy"},
        {"name": "media"},
        {"name": "china_local"},
        {"name": "wechat"},
    ]}),
    ("来源地域",       3,  {"options": [{"name": "global"}, {"name": "china"}]}),
    ("来源子类型",     3,  {"options": [
        {"name": "wechat_recruiting"},
        {"name": "wechat_media"},
        {"name": "wechat_thinktank"},
        {"name": "wechat_corporate"},
        {"name": "wechat_manual"},
    ]}),
    ("发布日期",       5,  {"date_formatter": "yyyy/MM/dd", "auto_fill": False}),
    ("收录日期",       5,  {"date_formatter": "yyyy/MM/dd", "auto_fill": False}),
    # Bilingual content
    ("中文标题",        1,  None),
    ("英文摘要",        1,  None),
    ("中文摘要",        1,  None),
    ("关键要点",        1,  None),
    # Pillars (3 her-specific)
    ("板块",           4,  {"options": [
        {"name": "research"},
        {"name": "corporate"},
        {"name": "policy"},
    ]}),
    # Competitor flag + stance
    ("是否竞品",        3,  {"options": [{"name": "是"}, {"name": "否"}]}),
    ("立场",           3,  {"options": [
        {"name": "backlash"},
        {"name": "persist"},
        {"name": "progress"},
        {"name": "controversy"},
        {"name": "mainstream"},
    ]}),
    # Three client-segment implications
    ("对女性成长客户的启示",         1,  None),
    ("对女性领导力客户的启示",        1,  None),
    ("对性别伙伴关系客户的启示",      1,  None),
    # Three client-segment relevance scores
    ("女性成长相关度",   2,  {"formatter": "0"}),
    ("女性领导力相关度", 2,  {"formatter": "0"}),
    ("性别伙伴相关度",   2,  {"formatter": "0"}),
    # Competitor intelligence
    ("竞品情报",        1,  None),
    # Tags & quality
    ("话题",           4,  None),
    ("行业",           4,  None),
    ("证据类型",       3,  {"options": [
        {"name": "peer-reviewed"},
        {"name": "industry-report"},
        {"name": "case-study"},
        {"name": "news"},
        {"name": "opinion"},
        {"name": "regulatory"},
    ]}),
    ("严谨度",         2,  {"formatter": "0"}),
    ("综合相关性",     2,  {"formatter": "0"}),
]


def auth() -> str:
    r = requests.post(
        f"{BASE}/auth/v3/tenant_access_token/internal",
        json={
            "app_id": SETTINGS.feishu_app_id,
            "app_secret": SETTINGS.feishu_app_secret,
        },
        timeout=15,
    )
    data = r.json()
    if data.get("code") != 0:
        raise RuntimeError(f"Feishu auth failed: {data}")
    return data["tenant_access_token"]


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--dry-run", action="store_true")
    args = p.parse_args()

    if not SETTINGS.feishu_app_id or "xxxx" in SETTINGS.feishu_app_id.lower():
        print("✗ FEISHU_APP_ID not configured")
        return 1
    if not SETTINGS.feishu_bitable_app_token or "xxxx" in SETTINGS.feishu_bitable_app_token.lower():
        print("✗ FEISHU_BITABLE_APP_TOKEN not configured")
        return 1

    token = auth()
    H = {"Authorization": f"Bearer {token}",
         "Content-Type": "application/json; charset=utf-8"}
    app = SETTINGS.feishu_bitable_app_token
    tbl = SETTINGS.feishu_bitable_table_id

    # 1) List existing fields
    r = requests.get(
        f"{BASE}/bitable/v1/apps/{app}/tables/{tbl}/fields",
        headers=H,
        timeout=15,
    )
    existing = {f["field_name"]: f for f in (r.json().get("data") or {}).get("items", [])}
    print(f"Existing fields ({len(existing)}): {sorted(existing)}")
    print()

    # 2) Rename primary text field to '标题' if needed
    primary = next((f for f in existing.values() if f.get("is_primary")), None)
    if primary and primary["field_name"] != "标题" and "标题" not in existing:
        body = {"field_name": "标题", "type": 1}
        print(f"  ▸ rename primary '{primary['field_name']}' → '标题'")
        if not args.dry_run:
            requests.put(
                f"{BASE}/bitable/v1/apps/{app}/tables/{tbl}/fields/{primary['field_id']}",
                headers=H,
                data=json.dumps(body, ensure_ascii=False).encode("utf-8"),
                timeout=15,
            )

    # 3) Re-fetch
    if not args.dry_run:
        r = requests.get(
            f"{BASE}/bitable/v1/apps/{app}/tables/{tbl}/fields",
            headers=H,
            timeout=15,
        )
        existing = {f["field_name"]: f for f in (r.json().get("data") or {}).get("items", [])}

    # 4) Add each missing field
    added = []
    skipped = []
    for name, ftype, prop in FIELDS:
        if name in existing:
            skipped.append(name)
            continue
        body = {"field_name": name, "type": ftype}
        if prop:
            body["property"] = prop
        print(f"  ▸ add {name}  type={ftype}")
        if not args.dry_run:
            r = requests.post(
                f"{BASE}/bitable/v1/apps/{app}/tables/{tbl}/fields",
                headers=H,
                data=json.dumps(body, ensure_ascii=False).encode("utf-8"),
                timeout=15,
            )
            d = r.json()
            if d.get("code") != 0:
                print(f"    ✗ failed: {d.get('msg', '')[:120]}")
                continue
        added.append(name)

    print()
    print(f"=== Done. Added {len(added)} field(s); skipped {len(skipped)} already-present ===")
    if args.dry_run:
        print("(dry-run — no changes applied)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
