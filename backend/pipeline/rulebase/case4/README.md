# rulebase/case4 — Alakazam（LB 5位実績）

ルールベースエージェント。Alakazam の Powerful Hand（手札 1 枚につき 20 ダメージ）を主軸に、Kadabra/Alakazam の Psychic Draw・Dudunsparce の Run Away Draw・Fezandipiti ex の Flip the Script でドローエンジンを構築し、手札を増やして火力に変換する。公式サンプルより高度なルールベースで、リーダーボード 5 位実績。

| 項目 | 値 |
|------|-----|
| デッキ | Alakazam（フーディン軸） |
| 出典 | [ryotasueyoshi/rule-based-not-psychic-alakazam-best-5th](https://www.kaggle.com/code/ryotasueyoshi/rule-based-not-psychic-alakazam-best-5th) |
| Kaggle スコア（基準） | 799.6（Best LB 5th） |

## 構成
- `main.py` — Kaggle エントリポイント兼エージェント本体。`agent(obs_dict: dict) -> list[int]` を top-level に公開。
- `deck.csv` — 60 枚のカード ID（ノートブックの明示 `deck.csv` セルをそのまま採用）。

> **Note**: `cg`（`cabt` エンジン）はローカルに無いため、ローカル実行・dry-run には submit 時に同梱される engine が必要。スコアは相対評価のため判断材料にしない。
