# rulebase/case5 — Dragapult ex「Phantom Dive or Go Home」

ルールベースエージェント。公式 Dragapult ex サンプル（case2）を発展させた派生。Phantom Dive で複数の気絶をセットアップし、1 ターンに最低 3 枚のサイドを取る上級者向けデッキ。直近更新版で、サンプルからスコアを伸ばしている。

| 項目 | 値 |
|------|-----|
| デッキ | Dragapult ex |
| 難易度 | Advanced |
| 出典 | [skarin/phantom-dive-or-go-home-a-dragapult-ex-deck](https://www.kaggle.com/code/skarin/phantom-dive-or-go-home-a-dragapult-ex-deck) |
| Kaggle スコア（基準） | 761.2 |
| 系譜 | case2（公式 Dragapult サンプル）の派生 |

## 構成
- `main.py` — Kaggle エントリポイント兼エージェント本体。`agent(obs_dict: dict) -> list[int]` を top-level に公開。
- `deck.csv` — 60 枚のカード ID。

> **Note**: `cg`（`cabt` エンジン）はローカルに無いため、ローカル実行・dry-run には submit 時に同梱される engine が必要。スコアは相対評価のため判断材料にしない。
