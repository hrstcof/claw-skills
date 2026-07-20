#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
本地对话检索器 (Local Conversation Retriever)
================================================
替代冻结的云端 conversation_search：直接解析 WorkBuddy 本地对话语料
  ~/.workbuddy/projects/<workspace>/<sessionId>.jsonl

每条 jsonl 记录字段（经实测）：
  - type: 'message' | 'reasoning' | 'file-history-snapshot' | ...
  - role: 'user' | 'assistant'  (仅 message 类型带 role)
  - timestamp: Unix 毫秒(int)
  - content: 用户为 list-of-parts 的 JSON 串 / 助手为纯文本串
  - sessionId / cwd

用法：
  python conv_local.py --date 2026-07-10
  python conv_local.py --since 2026-07-08 --until 2026-07-10 --kw labelU
  python conv_local.py --session <sessionId>
  python conv_local.py --kw "每日待办" --limit 20
"""
import argparse
import datetime
import glob
import json
import os
import sys

DEFAULT_BASE = r"C:\Users\hrstc\.workbuddy\projects"


def extract_text(content):
    """把 content 字段统一规整为纯文本。"""
    if content is None:
        return ""
    if isinstance(content, str):
        s = content.strip()
        if s.startswith("[") and ("type" in s or "text" in s):
            try:
                parts = json.loads(s)
                if isinstance(parts, list):
                    out = []
                    for p in parts:
                        if isinstance(p, dict):
                            out.append(p.get("text") or p.get("content") or "")
                        else:
                            out.append(str(p))
                    return "\n".join(x for x in out if x)
            except Exception:
                pass
        return s
    if isinstance(content, list):
        return "\n".join(extract_text(p) if isinstance(p, dict) else str(p) for p in content)
    if isinstance(content, dict):
        return content.get("text") or content.get("content") or ""
    return str(content)


def iter_messages(base):
    """遍历所有 jsonl，产出规整后的消息记录。"""
    files = glob.glob(os.path.join(base, "**", "*.jsonl"), recursive=True)
    for f in files:
        # 工作区目录名 = c-Users-hrstc-WorkBuddy-...  (可反推，但这里不强制)
        try:
            with open(f, encoding="utf-8") as fh:
                for line in fh:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        o = json.loads(line)
                    except Exception:
                        continue
                    ts = o.get("timestamp")
                    role = o.get("role")
                    typ = o.get("type")
                    if typ == "message" and role in ("user", "assistant"):
                        text = extract_text(o.get("content"))
                        if text:
                            yield {
                                "ts": ts,
                                "role": role,
                                "text": text,
                                "session": o.get("sessionId"),
                                "cwd": o.get("cwd"),
                                "file": f,
                            }
                    elif typ == "reasoning":
                        # 助手推理过程，单独标记，可选纳入
                        text = extract_text(o.get("content") or o.get("rawContent"))
                        if text:
                            yield {
                                "ts": ts,
                                "role": "assistant(reasoning)",
                                "text": text,
                                "session": o.get("sessionId"),
                                "cwd": o.get("cwd"),
                                "file": f,
                            }
        except Exception:
            continue


def to_dt(ts):
    if isinstance(ts, (int, float)):
        try:
            return datetime.datetime.fromtimestamp(ts / 1000, datetime.UTC)
        except Exception:
            return None
    return None


def date_filter(messages, since=None, until=None, date=None):
    out = []
    for m in messages:
        d = to_dt(m["ts"])
        if d is None:
            continue
        if date:
            if d.strftime("%Y-%m-%d") != date:
                continue
        if since and d < datetime.datetime.fromisoformat(since + "T00:00:00+00:00"):
            continue
        if until and d > datetime.datetime.fromisoformat(until + "T23:59:59+00:00"):
            continue
        out.append(m)
    return out


def search(keyword, base, since=None, until=None, date=None, limit=20, roles=None):
    kw = keyword.lower()
    msgs = list(iter_messages(base))
    msgs = date_filter(msgs, since, until, date)
    hits = [m for m in msgs if kw in m["text"].lower()]
    if roles:
        hits = [m for m in hits if m["role"] in roles]
    return hits[:limit]


def sessions_on(base, date=None, since=None, until=None):
    """返回按会话分组的 (sessionId, cwd, 首条user文本, 消息数, 时间跨度)。"""
    msgs = list(iter_messages(base))
    msgs = date_filter(msgs, since, until, date)
    by_sess = {}
    for m in msgs:
        s = m["session"]
        by_sess.setdefault(s, []).append(m)
    result = []
    for s, items in by_sess.items():
        items.sort(key=lambda x: x["ts"] or 0)
        first_user = next((i["text"] for i in items if i["role"] == "user"), "")
        first_user = first_user[:120].replace("\n", " ")
        dts = [to_dt(i["ts"]) for i in items if to_dt(i["ts"])]
        span = f"{min(dts).strftime('%H:%M')}-{max(dts).strftime('%H:%M')}" if dts else "?"
        result.append({
            "session": s,
            "cwd": items[0]["cwd"],
            "first_user": first_user,
            "count": len(items),
            "span": span,
        })
    result.sort(key=lambda x: x["session"])
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default=DEFAULT_BASE)
    ap.add_argument("--date")
    ap.add_argument("--since")
    ap.add_argument("--until")
    ap.add_argument("--kw")
    ap.add_argument("--session")
    ap.add_argument("--limit", type=int, default=20)
    ap.add_argument("--roles", default=None, help="逗号分隔，如 user,assistant")
    ap.add_argument("--mode", default="search", choices=["search", "sessions", "session"])
    args = ap.parse_args()

    base = args.base

    if args.mode == "sessions":
        rows = sessions_on(base, args.date, args.since, args.until)
        print(f"# sessions: {len(rows)}")
        for r in rows:
            print(f"[{r['span']}] {r['session']}  msgs={r['count']}  cwd={r['cwd']}")
            print(f"    > {r['first_user']}")
        return

    if args.mode == "session":
        msgs = [m for m in iter_messages(base) if m["session"] == args.session]
        msgs.sort(key=lambda x: x["ts"] or 0)
        for m in msgs:
            d = to_dt(m["ts"])
            t = d.strftime("%H:%M:%S") if d else "?"
            print(f"\n=== {m['role']} @ {t} ===")
            print(m["text"][:2000])
        return

    # default: search
    roles = args.roles.split(",") if args.roles else None
    hits = search(args.kw or "", base, args.since, args.until, args.date, args.limit, roles)
    print(f"# hits: {len(hits)}")
    for m in hits:
        d = to_dt(m["ts"])
        t = d.strftime("%Y-%m-%d %H:%M") if d else "?"
        snip = m["text"].replace("\n", " ")[:160]
        print(f"[{t}] {m['role']} | {m['session']}: {snip}")


if __name__ == "__main__":
    main()
