# Rulebase Cases

ルールベースにより構成されるエージェント群。各 case は独立した提出パッケージ（`main.py` + `deck.csv` + 同梱 `cg/` エンジン）。各 case の `main.py` は `agent(obs_dict: dict) -> list[int]` を top-level に公開し、`cabt` エンジンが提示する合法手をスコアリングして選択する。

`docs/competition/20260622_notebooks.md` の有力ルールベースノートブックを取り込んだもの。

## ディレクトリ構成

各 case は `submit.md` 準拠の thin-wrapper + `baseline/` サブパッケージ構成:

```
caseN/
├── main.py            # 12-15行の薄い entrypoint（sys.path.insert + from baseline.agent import agent）
├── deck.csv           # 60枚デッキ
└── baseline/
    ├── agent.py       # agent 本体（盤面集計・スコアリング・per-turn 状態は _Cache に集約）
    ├── cards.py       # card ID 定数 + 遅延 card_table()（初回呼び出しまで native を呼ばない）
    ├── deck.py        # 遅延 load_deck()
    └── scoring.py     # 純粋スコア関数（prize_count / pokemon_score 等。case3 は純粋関数が無く省略）
```

元のノートブックは `all_card_data()`（native `libcg.so`）を import 時に呼び、per-turn 状態を
モジュールグローバルで保持していた。リファクタで (1) native 呼び出しを遅延化（mac でも import 可・
テスト収集可）、(2) 可変グローバルを `_Cache` にカプセル化。**振る舞いは 1 手も変えていない**ことを
characterization テスト（録画 obs → action の完全一致, 全 case 計 1,128 手）で保証。

- 純粋ヘルパー unit: `tests/unit/pipeline/rulebase/caseN/test_scoring.py`（mac 実行可）
- parity（golden 一致）: `tests/e2e/pipeline/rulebase/caseN/test_agent_parity.py`（Docker/engine 必須）
- golden 録画: `dev/simulate record <case> --out <snapshots dir>`（Docker 内、`snapshots/*.jsonl`）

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

## ローカル対戦勝率

`cabt` エンジン上で全ペア総当たり、各ペア 200 戦（seat スワップで先攻/後攻を相殺、計 2000 戦）。実行は `dev/simulate roundrobin case1 case2 case3 case4 case5 -n 200`（linux/amd64 コンテナ、`backend/docker/README.md` 参照）。

### 総合（2000 戦）

| 順位 | Case | デッキ | 勝 - 敗 | 勝率 |
|:---:|------|--------|:---:|---:|
| 1 | case2 | Dragapult ex | 428 - 372 | **53.5%** |
| 2 | case4 | Alakazam | 426 - 374 | 53.2% |
| 3 | case5 | Dragapult ex (Phantom Dive) | 412 - 388 | 51.5% |
| 4 | case1 | Mega Lucario ex | 387 - 413 | 48.4% |
| 5 | case3 | Mega Abomasnow ex | 347 - 453 | 43.4% |

### Head-to-head（行の case の対 列 勝率 %、各 200 戦）

| 行＼列 | case1 | case2 | case3 | case4 | case5 |
|------|---:|---:|---:|---:|---:|
| case1 |  —   | 51.5 | 49.5 | 39.5 | 53.0 |
| case2 | 48.5 |  —   | 53.0 | 60.5 | 52.0 |
| case3 | 50.5 | 47.0 |  —   | 28.5 | 47.5 |
| case4 | 60.5 | 39.5 | 71.5 |  —   | 41.5 |
| case5 | 47.0 | 48.0 | 52.5 | 58.5 |  —   |

- 接戦が多く、**勝率は対戦数に強く依存**する。n=20 では case2≈65% / case4 最下位だったが、n=200 で case2/case4 が拮抗し case4 が 2 位へ。少数戦の勝率は信頼しない。
- 収束目安: 累積勝率が最終値 ±3% に収まる対戦数は全ペアで **n\*≤161**。粗い優劣（±5%）なら ~80 戦。
- 相性は非推移的: case4 は case3 に圧勝（71.5%）するが case5 には負け越し（41.5%）。
- 集計元: `data/output/simulate/pairs/*.jsonl`、推移図: `data/output/simulate/pairs_grid.png`。

> Kaggle のラダーレーティング（提出タイミング依存の相対評価）はエージェント優劣の判断に用いない。上記ローカル対戦実績で評価する（`.claude/rules/backend/pipeline.md`）。
