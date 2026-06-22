# Rulebase Cases

ルールベースにより構成されるエージェント群。各 case は独立した提出パッケージ（`main.py` + `deck.csv` + 同梱 `cg/` エンジン）。各 case の `main.py` は `agent(obs_dict: dict) -> list[int]` を top-level に公開し、`cabt` エンジンが提示する合法手をスコアリングして選択する。

`docs/competition/20260622_notebooks.md` の有力ルールベースノートブックを取り込んだもの。

## Status table

| Case | デッキ | 概要 | 出典ノートブック |
|------|--------|------|------|
| case1 | Mega Lucario ex | Mega Lucario ex をメインアタッカーに、Hariyama / Solrock をサブアタッカーとして切り替える中級者向けデッキ（公式サンプル・最多投票） | [A Sample Rule-Based Agent Mega Lucario ex Deck](https://www.kaggle.com/code/kiyotah/a-sample-rule-based-agent-mega-lucario-ex-deck) |
| case2 | Dragapult ex | Phantom Dive で複数の気絶をセットアップし、1ターンに最低3枚のサイドを取ることを狙う上級者向けデッキ（公式サンプル） | [A Sample Rule-Based Agent Dragapult ex Deck](https://www.kaggle.com/code/kiyotah/a-sample-rule-based-agent-dragapult-ex-deck) |
| case3 | Mega Abomasnow ex | Hammer-lanche で攻撃するシンプルな初心者向けデッキ。ルールベースの最小構成に近い（公式サンプル） | [A Sample Rule-Based Agent Mega Abomasnow ex Deck](https://www.kaggle.com/code/kiyotah/a-sample-rule-based-agent-mega-abomasnow-ex-deck) |
| case4 | Alakazam | Powerful Hand（手札1枚につき20ダメージ）を主軸に、複数のドローエンジンで手札を増やして火力に変換。LB5位実績 | [🤖 Rule-based, not psychic: Alakazam (Best: 5th)](https://www.kaggle.com/code/ryotasueyoshi/rule-based-not-psychic-alakazam-best-5th) |
| case5 | Dragapult ex (Phantom Dive) | 公式 Dragapult サンプル（case2）の発展派生。Phantom Dive 主軸で直近更新版 | [🐉 Phantom Dive or Go Home: A Dragapult ex Deck](https://www.kaggle.com/code/skarin/phantom-dive-or-go-home-a-dragapult-ex-deck) |


## 系譜

```
公式サンプル (kiyotah)
├── case1  Mega Lucario ex
├── case2  Dragapult ex ─────────► case5  Dragapult ex Phantom Dive (skarin)
└── case3  Mega Abomasnow ex

独立系
└── case4  Alakazam (ryotasueyoshi, LB 5th)
```
