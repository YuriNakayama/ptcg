# rulebase/case2 — Dragapult ex（公式サンプル）

ルールベースエージェント。Dragapult ex の Phantom Dive で複数の気絶をセットアップし、1 ターンに最低 3 枚のサイドを取ることを狙う上級者向けデッキ。

| 項目 | 値 |
|------|-----|
| デッキ | Dragapult ex |
| 難易度 | Advanced |
| 出典 | [kiyotah/a-sample-rule-based-agent-dragapult-ex-deck](https://www.kaggle.com/code/kiyotah/a-sample-rule-based-agent-dragapult-ex-deck) |
| Kaggle スコア（基準） | 600（公式サンプル） |

## 構成
- `main.py` — Kaggle エントリポイント兼エージェント本体。`agent(obs_dict: dict) -> list[int]` を top-level に公開。
- `deck.csv` — 60 枚のカード ID。

> **Note**: `cg`（`cabt` エンジン）はローカルに無いため、ローカル実行・dry-run には submit 時に同梱される engine が必要。スコアは相対評価のため判断材料にしない。
