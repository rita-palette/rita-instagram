#!/usr/bin/env python3
"""アカウントと直近の投稿の数字を集計して reports/YYYY-MM-DD.md に書き出す。"""
import datetime as dt
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from publish import call, IG_USER, ROOT, JST  # noqa: E402


def safe(fn):
    try:
        return fn()
    except RuntimeError as e:
        return {"error": str(e)[:200]}


def main():
    today = dt.datetime.now(JST).date()
    acct = call("GET", IG_USER, {"fields": "username,followers_count,follows_count,media_count"})
    since = int((dt.datetime.now(JST) - dt.timedelta(days=7)).timestamp())
    until = int(dt.datetime.now(JST).timestamp())
    week = safe(lambda: call("GET", f"{IG_USER}/insights", {
        "metric": "reach,profile_views,website_clicks,accounts_engaged",
        "metric_type": "total_value", "period": "day", "since": since, "until": until}))
    media = call("GET", f"{IG_USER}/media", {
        "fields": "id,caption,media_type,timestamp,permalink,like_count,comments_count", "limit": 10})["data"]

    lines = [f"# 週次レポート {today}", "",
             f"- フォロワー: {acct['followers_count']}人",
             f"- 投稿数: {acct['media_count']}件", ""]
    if "data" in week:
        lines.append("## 直近7日間")
        for m in week["data"]:
            lines.append(f"- {m['name']}: {m.get('total_value', {}).get('value')}")
        lines.append("")
    lines += ["## 直近の投稿", "", "| 日付 | 種類 | いいね | コメント | 保存 | リーチ | リンク |", "| --- | --- | --- | --- | --- | --- | --- |"]
    for m in media:
        ins = safe(lambda: call("GET", f"{m['id']}/insights", {"metric": "reach,saved"}))
        vals = {d["name"]: d["values"][0]["value"] for d in ins.get("data", [])}
        lines.append(f"| {m['timestamp'][:10]} | {m['media_type']} | {m.get('like_count', '')} | "
                     f"{m.get('comments_count', '')} | {vals.get('saved', '')} | {vals.get('reach', '')} | {m['permalink']} |")
    out = ROOT / "reports" / f"{today}.md"
    out.parent.mkdir(exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(out)


if __name__ == "__main__":
    main()
