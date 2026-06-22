# rulebase/case1 — Mega Lucario ex（公式サンプル）

ルールベースエージェント。Mega Lucario ex をメインアタッカーに据え、Hariyama / Solrock をサブアタッカーとして状況に応じて切り替える中級者向けデッキ。`cabt` エンジンが提示する合法手にスコアを付け、降順で選択する典型的なルールベース構成。

| 項目 | 値 |
|------|-----|
| デッキ | Mega Lucario ex |
| 難易度 | Intermediate |
| 出典 | [kiyotah/a-sample-rule-based-agent-mega-lucario-ex-deck](https://www.kaggle.com/code/kiyotah/a-sample-rule-based-agent-mega-lucario-ex-deck) |
| Kaggle スコア（基準） | 600（公式サンプル・最多投票） |

## 構成
- `main.py` — Kaggle エントリポイント兼エージェント本体。`agent(obs_dict: dict) -> list[int]` を top-level に公開。`deck.csv` を読み、`cg.api` で合法手を評価。
- `deck.csv` — 60 枚のカード ID。

> **Note**: `cg`（`cabt` エンジン）はローカルに無いため、ローカル実行・dry-run には submit 時に同梱される engine が必要。スコアは相対評価のため判断材料にしない（`.claude/rules/backend/pipeline.md` 参照）。
