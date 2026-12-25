# 千葉県議会 議案一覧
千葉県議会の議案・発議案・請願を、会派別の賛否・委員会の審査結果つきで会期ごとに一覧にするサイト（令和6年2月会から）。

- 公開ページ: https://nzanke.github.io/chiba-gikai/
- `scripts/collect.py [会期数]` 県議会サイトの議案一覧・賛否一覧表（PDF）・委員会審査結果 → `data/sessions/`
- `scripts/gaiyou.py [会期数]` 県の「議案の概要」と知事の提案理由 → `data/gaiyou/`
- `data/summary.json` 内容の短い説明（会期ごと。例 `"8-12": {"議10": "…"}`）
- `scripts/build.py` 画面用の `docs/data/` を作る
- 毎朝6時台に GitHub Actions が最近2会期を取り直す
