# rita-instagram

Ritaパレット（@rita_palette）の Instagram 運用リポジトリ。

## ルール
- 投稿は `posts/YYYY-MM-DD-名前/` に置く。`post.json` と画像・動画（JPEG / MP4）。
- `status` は `draft` → `approved` → `published`。**Hirotakaさんの承認がない投稿を `approved` にしない。**
- 子どもの顔が写る素材は、保護者の掲載許可がある旨をHirotakaさんが確認したものだけを使う。
- このリポジトリは公開。置くのはInstagramに公開予定の素材だけ。鍵やパスワードは置かない。
- 鍵はクラウド環境のネットワークシークレット（graph.facebook.com 宛てに Authorization を自動付与）。60日ごとに作り直しが必要。

## コマンド
- `python3 scripts/publish.py --dry-run` 公開対象の確認
- `python3 scripts/publish.py` 承認済みで予定時刻を過ぎた投稿を公開
- `python3 scripts/publish.py --check posts/...` 公開せずに素材の取得だけ確認
- `python3 scripts/insights.py` 週次レポートを `reports/` に作成
- `python3 scripts/make_card.py` 文字の告知画像を作成
