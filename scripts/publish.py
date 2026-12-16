#!/usr/bin/env python3
"""承認済み（status: approved）で予定時刻を過ぎた投稿を Instagram に公開する。

鍵（アクセストークン）はこのスクリプトには書かない。クラウド環境のネットワークシークレットが
graph.facebook.com へのリクエストに Authorization ヘッダーを自動で付ける。

使い方:
  python3 scripts/publish.py            # 公開対象を公開する
  python3 scripts/publish.py --dry-run  # 何が公開されるかだけ表示する
  python3 scripts/publish.py --check POST_DIR  # 公開せずに、Meta が画像を取得できるかだけ確かめる
"""
import argparse
import datetime as dt
import json
import pathlib
import sys
import time
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
CONFIG = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
API = f"https://graph.facebook.com/{CONFIG['graph_api_version']}"
IG_USER = CONFIG["ig_user_id"]
RAW_BASE = f"https://raw.githubusercontent.com/{CONFIG['github_repo']}/main"
JST = dt.timezone(dt.timedelta(hours=9))


def call(method, path, params=None):
    data = None
    url = f"{API}/{path}"
    if method == "GET" and params:
        url += "?" + urllib.parse.urlencode(params)
    elif params:
        data = urllib.parse.urlencode(params).encode()
    req = urllib.request.Request(url, data=data, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"{method} {path}: {e.read().decode(errors='replace')}") from None


def media_url(post_dir, name):
    rel = post_dir.relative_to(ROOT).as_posix()
    return f"{RAW_BASE}/{urllib.parse.quote(rel)}/{urllib.parse.quote(name)}"


def wait_ready(container_id, limit=60):
    for _ in range(limit):
        st = call("GET", container_id, {"fields": "status_code,status"})
        if st.get("status_code") == "FINISHED":
            return
        if st.get("status_code") in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"container {container_id}: {st}")
        time.sleep(5)
    raise RuntimeError(f"container {container_id} not ready")


def item_params(post_dir, name, carousel=False):
    p = {}
    if name.lower().endswith((".mp4", ".mov")):
        p["media_type"] = "VIDEO" if carousel else "REELS"
        p["video_url"] = media_url(post_dir, name)
    else:
        p["image_url"] = media_url(post_dir, name)
    if carousel:
        p["is_carousel_item"] = "true"
    return p


def build_container(post_dir, post):
    files = post["media"]
    if len(files) == 1:
        p = item_params(post_dir, files[0])
        p["caption"] = post["caption"]
        if post.get("share_to_feed") is False:
            p["share_to_feed"] = "false"
        cid = call("POST", f"{IG_USER}/media", p)["id"]
        wait_ready(cid)
        return cid
    children = []
    for f in files:
        cid = call("POST", f"{IG_USER}/media", item_params(post_dir, f, carousel=True))["id"]
        wait_ready(cid)
        children.append(cid)
    cid = call("POST", f"{IG_USER}/media", {
        "media_type": "CAROUSEL", "children": ",".join(children), "caption": post["caption"]})["id"]
    wait_ready(cid)
    return cid


def due_posts():
    now = dt.datetime.now(JST)
    for pj in sorted(ROOT.glob("posts/*/post.json")):
        post = json.loads(pj.read_text(encoding="utf-8"))
        if post.get("status") != "approved":
            continue
        when = dt.datetime.fromisoformat(post["scheduled_at"])
        if when <= now:
            yield pj, post


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check")
    a = ap.parse_args()

    if a.check:
        d = (ROOT / a.check).resolve()
        post = json.loads((d / "post.json").read_text(encoding="utf-8"))
        cid = build_container(d, post)
        print(f"OK: Meta が素材を取得できました（未公開のコンテナ {cid}、24時間で自動的に消えます）")
        return

    for pj, post in due_posts():
        print(f"公開対象: {pj.parent.name} ({post['scheduled_at']})")
        if a.dry_run:
            continue
        cid = build_container(pj.parent, post)
        media_id = call("POST", f"{IG_USER}/media_publish", {"creation_id": cid})["id"]
        info = call("GET", media_id, {"fields": "permalink,timestamp"})
        post.update(status="published", media_id=media_id,
                    permalink=info.get("permalink"), published_at=info.get("timestamp"))
        pj.write_text(json.dumps(post, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"公開しました: {info.get('permalink')}")


if __name__ == "__main__":
    sys.exit(main())
