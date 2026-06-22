# rulebase/case3 — Mega Abomasnow ex（公式サンプル）

ルールベースエージェント。Hammer-lanche で攻撃するシンプルな初心者向けデッキ。ルールベースの最小構成に近く、改良の出発点として扱いやすい。

| 項目 | 値 |
|------|-----|
| デッキ | Mega Abomasnow ex |
| 難易度 | Beginner Friendly |
| 出典 | [kiyotah/a-sample-rule-based-agent-mega-abomasnow-ex-deck](https://www.kaggle.com/code/kiyotah/a-sample-rule-based-agent-mega-abomasnow-ex-deck) |
| Kaggle スコア（基準） | 509.6（公式サンプル） |

## 構成
- `main.py` — Kaggle エントリポイント兼エージェント本体。`agent(obs_dict: dict) -> list[int]` を top-level に公開。
- `deck.csv` — 60 枚のカード ID。

> **Note**: `cg`（`cabt` エンジン）はローカルに無いため、ローカル実行・dry-run には submit 時に同梱される engine が必要。スコアは相対評価のため判断材料にしない。
