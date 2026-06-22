# PTCG: Pokémon TCG AI Battle Challenge

Kaggle [Pokémon Trading Card Game AI Battle Challenge](https://www.kaggle.com/competitions/pokemon-tcg-ai-battle)（PTCG ABC / 「ポケカ ABC」）参戦リポジトリ。Standard フォーマットのポケモンカードゲームをフルマッチで対戦する **AI訓練エージェント** を開発します。

ポケモンカードは **不完全情報ゲーム** です。相手の手札・山札の並び・サイドの配置はすべて非公開で、「相手が何を持っているか分からない」中で先読み・適応・確実な意思決定を行うことが本質的な難しさです。

## 大会概要

- **主催**: Kaggle / 株式会社ポケモン / 東京大学 松尾研究所 / HEROZ（協力: Google, Google Cloud, NVIDIA）
- **種別**: Simulation Competition（自動対戦によるレーティング戦）
- **2カテゴリ構成**:
  - **Simulation Category**: AI訓練エージェントを提出し、Kaggle 上で自動対戦。賞金なし（実力評価とランキングのみ）。
  - **Strategy Category**: エージェントの戦略ロジック・デッキ設計を説明するレポートを提出。上位8チームに **各 $30,000** + 2nd Round 進出権。
- **2nd Round（年末以降）**: 優勝 **$50,000** / 準優勝 **$30,000**（参加者には各 $3,000 の Google Cloud クレジット）

### エージェントに求められる能力

| 能力 | 説明 |
|------|------|
| **盤面認識** | 観測 `obs_dict`（ゲームログ・盤面・合法手リスト）を解釈 |
| **不確実性下の判断** | 非公開情報（相手手札・山札・サイド）を踏まえた期待値判断 |
| **行動選択** | 提示された合法手の **インデックス** を返す（デッキ選択時は60枚のカードIDを返す） |
| **頑健性** | 絶対にクラッシュしない（常に合法なフォールバックを返す）・制限時間を守る |

## ゲームルール概要

- **エンジン**: `cabt`（`kaggle-environments` 上に構築されたポケモンカード対戦シミュレータ）
- **デッキ**: 主催が指定するカードリストのみから構成する **60枚デッキ**（`deck.csv`）。リスト外カードは使用不可
- **対戦形式**: Standard フォーマット 1v1。**1プレイヤーあたり最大10分**、タイムアウトは敗北
- **勝利条件**: (a) **サイド6枚** をすべて取る / (b) 相手の場のポケモンを **すべてきぜつ** させる / (c) 相手が自分の番の最初に **山札を引けない**
- **きぜつ（KO）とサイド**: ポケモンをきぜつさせるとサイドを取る。枚数はカード種別で異なる（通常 1 / ex・V・VSTAR 2 / VMAX 3）

詳細は [`docs/competition/abstract.md`](docs/competition/abstract.md) を参照。

## 大会スケジュール

| 日程 (JST) | イベント |
|------------|---------|
| 2026-06-16 20:00 | 1st Round 開始 |
| 2026-08-17 08:59 | Simulation Category 締切 |
| 2026-09-14 08:59 | Strategy Category 締切 |
| 2026年末以降 | 2nd Round（会場でのファイナル） |

### 評価方式

各提出はレーティングラダー上で他参加者の提出物と自動対戦し、**Kaggle 独自のレーティング（Elo系）** がリアルタイム更新される。

- 1日最大 **5提出**、**最新2件** がラダー採点の対象
- レーティングは対戦の勝敗で更新される

> **注意**: レーティングは他参加者の提出物との **相対評価** であり、対戦相手プールが時間とともに変化するため、同一エージェントでも提出タイミングで順位が大きく変動する。よって **エージェントの優劣はローカル対戦実績（自己対戦・ローカル head-to-head）で評価し、Kaggle のラダーレーティング単体を判断材料にしない**。

## Technology Stack

- **Language**: Python 3.13
- **Simulator**: `cabt`（`kaggle-environments` ベースのポケモンカード対戦エンジン）
- **Numerics**: NumPy, Pandas, Polars
- **AI / RL**: PyTorch / Stable-Baselines3 など（必要に応じて導入）
- **Testing**: Pytest + pytest-cov, Ruff, Mypy
- **Package Management**: UV

## エージェント I/O

エンジンは決定ごとに単一のエントリポイントを呼び出します。

```python
def agent(obs_dict) -> list[int]:
    # obs_dict: ゲームログ・現在の盤面・合法手リストを含む観測
    # return:   選んだ合法手のインデックス列（デッキ選択時は60枚のカードID）
    ...
```

エンジンは常に **合法手のみ** を提示するため、エージェントは「どの合法手を選ぶか」（インデックス）を返すだけでよい。提出物は `main.py`（トップ階層）+ `deck.csv` + エンジンフォルダを含む `tar.gz`。

## Folder Structure

```
backend/                Python 実装一式 (pyproject.toml / uv.lock はここに配置)
  src/
    dataset/            対戦ログ管理 (selfplay 実行 + Kaggle scraper + storage)
      schema/           MatchRecord 等のドメイン型
      storage/          parquet 書き出し・読み出し・分析
      selfplay/         cabt / kaggle-environments ラッパー・自己対戦 runner
      kaggle/           Kaggle EpisodeService scraper
    simulate/           cabt 対戦シミュレーションのラッパー
    evaluate/           クロス case 評価 (metrics / vs_baseline / snapshot_update)
    submit/             Kaggle 提出の archive / validator / uploader
    utils/              共有ユーティリティ (repo_root, gpu_bench 等)
    gpu/                GPU プロバイダ CLI (vast / runpod / kaggle)
  pipeline/
    rulebase/           ルールベース戦略パイプライン (case<N>)
    imitation/          模倣学習パイプライン (case<N>)
    reinforce/          強化学習パイプライン (case<N>, _bench は dev 専用)
  tests/                Pytest unit / integration tests
infra/                  Terraform によるインフラ管理 (AWS 等)
  environment/          環境別 root module (dev / staging / prod)
  module/               再利用可能な共有モジュール
data/                   4 層構造 (gitignore / メインリポジトリへの symlink, DVC 管理)
  lake/                 生データ層
    selfplay/matches/   self-play リプレイ・index
    kaggle_episodes/matches/  Kaggle 上位リプレイ・index
  processed/            クレンジング層
  mart/                 集計済み層 (学習向け parquet)
    imitation/case1/    imitation/case1 用 train/val.parquet
  output/               生成物 (GPU 学習モデル / Kaggle 提出アーカイブ + 履歴 等)
dev/                    Development scripts
  setup                 Install dependencies (uv sync)
  format                Code formatting (ruff)
  lint                  Static analysis (ruff + mypy)
  test-bot              Bot CI (format check -> lint -> type check -> pytest)
  create-worktree       Create git worktree with .env copy
docs/
  competition/          コンペ仕様まとめ（abstract.md 等）
  experiment/           実験計画・結果（命名規則は `.claude/rules/docs.md`）
  plans/                Feature plans
```

Python コマンドは `backend/` 配下で `uv run ...` として実行するか、`dev/*` スクリプト経由で呼び出してください（スクリプトは内部で `cd backend` します）。

## Commands

```bash
dev/setup            # Install dependencies (uv sync)
dev/format           # Code formatting (ruff)
dev/lint             # Static analysis (ruff + mypy)
dev/test-bot         # CI (format check -> lint -> type check -> pytest)
dev/create-worktree  # Create git worktree with .env copy
dev/dvc              # DVC operations (setup / pull / repro / push / dag / add)
```

## Data / Model Management (DVC)

学習データ・前処理済み parquet・モデル重み・評価メトリクスは **DVC + S3** で版管理します。
Git はコードと `dvc.yaml` / `dvc.lock` / `params.yaml` を追跡し、実データ本体は S3 に push/pull します。

### 初回セットアップ

```bash
# 1) AWS CLI に ptcg プロファイルを用意しておく (infra/environment/dev で作成した IAM user の key)
# 2) リポジトリ側のローカル設定 (cache 共有 + profile)
dev/dvc setup

# 3) データ取得 (S3 remote から)
dev/dvc pull
```

### Pipeline 再実行 (`dvc repro`)

```bash
dev/dvc repro                            # 全 stage 依存グラフで差分再実行
dev/dvc repro preprocess_imitation_case1 # 単 stage
dev/dvc dag                              # DAG 描画
dev/dvc status                           # 差分一覧
```

変更した成果物を S3 に共有:

```bash
uv run --directory backend dvc push
git add dvc.lock params.yaml data/mart/imitation/case1/eval_metrics.json
git commit -m "..."
```

Stage 定義は `dvc.yaml`、パラメータは `params.yaml`（Python CLI は `--config` を持たず params.yaml を固定読み）。

### ローカル対戦履歴 (`data/lake/selfplay/matches/`)

selfplay runner が生成する 1v1 の対戦ログ (index.parquet + replays/) は `dvc add` でディレクトリ単位に track しています。`.dvc` メタファイル (`data/lake/selfplay/matches.dvc`) のみ git で追跡され、実データは S3 remote に push します。

```bash
# 手動で dvc add する場合
uv run --directory backend dvc add data/lake/selfplay/matches

# 変更を共有
git add data/lake/selfplay/matches.dvc
git commit -m ":sparkles: selfplay: N 件追加"
uv run --directory backend dvc push
```

別 worktree や clean clone から復元するには `dvc pull data/lake/selfplay/matches.dvc` を実行します。Kaggle scraper が出力する `data/lake/kaggle_episodes/matches/` も同様に `dvc add` で管理されています。

> **注意**: `.dvc/cache` は worktree 間で共有 (`/Users/user/project/ptcg/.dvc/cache`) のため、複数 worktree で同時に `dvc add` / `dvc pull` を走らせると lock 競合する可能性があります。順次実行してください。

### インフラ (S3 bucket + IAM)

Terraform 管理。詳細は [`infra/environment/dev/README.md`](infra/environment/dev/README.md) を参照。

## Evaluation Framework (`backend/src/dataset/`)

ローカルでの対戦実行・データ蓄積・分析・再生、および Kaggle 上位リプレイの取得を提供する汎用フレームワーク。以下のコマンドは `backend/` ディレクトリ配下で実行します。

```bash
cd backend

# 最新 10 件を一覧
uv run python -m dataset list --limit 10

# 指定 match_id のリプレイを検査
uv run python -m dataset replay-inspect <match_id>

# Kaggle 上位リプレイをスクレイプ (data/lake/kaggle_episodes/ に保存)
uv run python -m dataset kaggle scrape --top 20
```

- **データ**: Parquet に指標、`replays/{match_id}.json.gz` に env.toJSON。
- **分析**: `dataset.storage.analyze.agent_winrate(...)` 等を呼ぶ。

## Glossary

| Term | Description |
|------|-------------|
| PTCG ABC | Pokémon Trading Card Game AI Battle Challenge。Kaggle 主催の不完全情報カードゲーム対戦コンペ |
| cabt | 対戦が走る公式ポケモンカード対戦エンジン（`kaggle-environments` ベース） |
| `obs_dict` | 1ターンごとの観測。ゲームログ・盤面・合法手リストを含む |
| 合法手 | エンジンが提示する選択肢。エージェントはそのインデックスを返す |
| デッキ | 指定カードプールから組む固定60枚デッキ (`deck.csv`) |
| サイド | 各プレイヤーが裏向きに6枚置くカード。6枚取り切ると勝利 |
| きぜつ (KO) | 相手ポケモンの HP を 0 に → サイドを取る（種別で 1 / 2 / 3 枚） |
| Rating | Kaggle の自動レーティングラダー（Elo 系）。勝敗で更新 |

## data processing flow

|   layer   |    directory     | description                                                                                                                                          |
| :-------: | :--------------: | :--------------------------------------------------------------------------------------------------------------------------------------------------- |
| datalake  |   `data/lake`    | 整備されていない生データを配置する.                                                                                                                  |
| cleansing | `data/processed` | 生データから必要な情報を落とさずにクレンジング（欠損補完や異常値処理など）した前処理済みデータを配置する。                                           |
| datamart  |   `data/mart`    | クレンジング層のデータに対して集約や結合、カラムの追加などを行い、分析に利用する形に整形したデータを配置する。重要な集計ロジックはここに集約させる。 |

```mermaid
graph LR
    subgraph datalake layer
    direction TB
        source_a@{shape: cyl, label: "data source A"}
        source_b@{shape: cyl, label: "data source B"}
        source_c@{shape: cyl, label: "data source C"}
    end

    subgraph cleansing layer
    direction TB
        processed_a@{shape: cyl, label: "processed data A"}
        processed_b@{shape: cyl, label: "processed data B"}
        processed_c@{shape: cyl, label: "processed data C"}
    end
    subgraph datamart layer
    direction TB
        mart_x@{shape: cyl, label: "data mart X"}
        mart_y@{shape: cyl, label: "data mart Y"}
    end
    source_a --> processed_a
    source_b --> processed_b
    source_c --> processed_c
    processed_a --> mart_x
    processed_b --> mart_x
    processed_c --> mart_y
```


## Links

- [Kaggle: PTCG AI Battle Challenge — Simulation](https://www.kaggle.com/competitions/pokemon-tcg-ai-battle)
- [Kaggle: PTCG AI Battle Challenge — Strategy](https://www.kaggle.com/competitions/pokemon-tcg-ai-battle-challenge-strategy)
- [公式サイト (ポケカ ABC)](https://ptcg-abc.pokemon.co.jp/)
- [コンペ概要まとめ](docs/competition/abstract.md)
