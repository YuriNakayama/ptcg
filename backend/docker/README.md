# Local cabt match runner (Docker)

`cabt` の対戦エンジン `cg`（`libcg.so`）は **Linux x86-64 専用**で、macOS / Apple Silicon では `dlopen` できません。そのためローカル対戦は linux/amd64 コンテナ内で実行します。

## 必要なもの

| # | 項目 | 取得方法 |
|---|------|---------|
| 1 | Docker（buildx, linux/amd64 emulation） | Docker Desktop |
| 2 | 競技 `cg` エンジン一式（`api.py` + `libcg.so` 等） | `backend/docker/vendor/cg/` に配置（下記） |
| 3 | 各 case の `main.py` + `deck.csv` | `backend/pipeline/rulebase/caseN/`（追加済み） |

### `cg` エンジンの取得（初回のみ）

競技データの `sample_submission/cg` を vendor 配置します（gitignore 済み・バイナリのため非追跡）。

```bash
mkdir -p backend/docker/vendor/cg
for f in __init__.py api.py game.py sim.py utils.py libcg.so cg.dll; do
  kaggle competitions download pokemon-tcg-ai-battle -f "sample_submission/cg/$f" -p backend/docker/vendor/cg
done
```

## 使い方

`dev/simulate` がイメージのビルド（初回のみ）とコンテナ実行をまとめて行います。

```bash
# 2エージェントの head-to-head（N戦・seat 自動スワップ）
dev/simulate match rulebase/case1 rulebase/case2 -n 20

# 総当たり + リーダーボード
dev/simulate roundrobin case1 case2 case3 case4 case5 -n 20

# pyproject.toml / uv.lock を変えた後はイメージ再ビルド
FORCE_BUILD=1 dev/simulate --help
```

`case1` のような短縮参照は `pipeline/rulebase/` 配下で解決されます。`rulebase/case1` のような family 付きも可。

## 仕組み

- イメージ: `python:3.13-slim` (linux/amd64) に `uv sync` で依存を焼き込み。リポジトリは `/work` にマウント（`pipeline/` の編集は再ビルド不要）。
- `cg` は `PYTHONPATH=/work/backend/docker/vendor` 経由で `import cg.api` 解決。Kaggle 提出時に `cg/` を tar.gz へ同梱するのと同じ構造。
- runner（`backend/src/simulate/`）が各 case の `main.py` を**マッチごとに独立 import**（`os.chdir` で `deck.csv` を解決、global state の漏れを防止）し、`kaggle_environments.make("cabt")` で対戦。
- `reward`（+1 勝 / -1 敗 / 0 分）から勝率を集計。

> 勝率はローカル対戦実績であり、Kaggle のラダーレーティングとは別物（`.claude/rules/backend/pipeline.md`）。
