---
paths:
  - "**/*.py"
  - "**/*.ipynb"
---

# Python Rules

**General Python rules** for editing `.py` / `.ipynb` files in this repository. Auto-loaded across every region that contains Python code (`backend/`, `pipeline/`, tests, notebooks, etc.).

For case-directory submit structure see `.claude/rules/backend/pipeline.md`. For pytest conventions see `.claude/rules/backend/tests.md`.

`pyproject.toml` / `uv.lock` / `.python-version` sit at `backend/` root, and `uv run ...` commands are expected to execute from `backend/`.

## Backend Module Architecture (`backend/src/**`)

`backend/src/` holds the shared **development** libraries (not submitted to Kaggle).
Each subdirectory is exposed as a top-level package via `[tool.hatch.build.targets.wheel] packages`, so imports are bare (`from utils.repo_root import ...`, `from dataset...`):

```
backend/src/
  submit/          Kaggle submission packaging / validation / quota (python -m submit)
  dataset/         Selfplay & Kaggle-episode data pipeline (python -m dataset)
  evaluate/        Cross-case eval (metrics, vs_baseline, snapshot_update)
  utils/           Shared utilities (repo_root, gpu_bench, etc.)
  simulate/        cabt 対戦シミュレーションのラッパー
  gpu/             GPU provider CLIs (one subpackage per provider):
    vast/          Vast.ai GPU pod control CLI (python -m gpu.vast)
    runpod/        RunPod GPU pod control CLI (python -m gpu.runpod)
    kaggle/        Kaggle Notebook GPU training CLI (python -m gpu.kaggle)
```

Agent implementations live under `backend/pipeline/<family>/case<N>/` (see
`.claude/rules/backend/pipeline.md`).

### Module Design Principles

- Each module owns a single responsibility
- Express inter-module dependencies via explicit imports
- Keep feature extraction and policies loosely coupled so they can be swapped
- Minimize dependencies in the submission entrypoint (`pipeline/<family>/case<N>/main.py`); avoid heavy imports unavailable in the Kaggle runtime

## General Principles

- Comply with PEP 8 and write Pythonic code
- Methods should have referential transparency and idempotency
- Return early and keep nesting shallow
- Follow the Single Responsibility Principle
- Keep third-party libraries to a minimum
- Always import at the top of the file
- No backward compatibility concerns — remove unnecessary code
- Minimize lines of code
- Avoid excessive commenting and logging
- Don't implement temporary measures — make fundamental changes
- 200-400 lines per file typical, 800 max
- NEVER mutate objects — always create new instances

## Type Hints & Naming

- Use Python 3.13 standard types (`list[str]`, `str | None` instead of `List`, `Optional`)
- Avoid `Any` type, `cast`, and `type: ignore` comments
- Type hints for all function arguments and return values
- `snake_case` (functions/variables), `PascalCase` (classes), `UPPER_SNAKE_CASE` (constants)

```python
# GOOD
def select_action(obs: Observation) -> list[Action]:
    ...

# BAD
def select_action(obs) -> Any:
    ...
```

## Agent Performance Conventions

ポケモンカードは離散的な不完全情報ゲーム。各決定で `cabt` エンジンが合法手リストを提示し、エージェントはそのインデックスを返す（`agent(obs_dict) -> list[int]`）。連続盤面のベクトル化ではなく、**探索・推論の時間予算** が制約になる。

- 時間予算は **1マッチあたり最大10分／プレイヤー**（タイムアウトは敗北）。1手ごとの探索深さ・反復回数はこの累積予算に収まるよう設計する
- **絶対にクラッシュしない**: 例外時も必ず合法手のフォールバック（例: 合法手リストの先頭インデックス）を返す
- 重い前計算（カードのルックアップテーブル、デッキ統計）は初手の前に一度だけ行いキャッシュする
- マジックナンバー（手札上限・サイド枚数 `PRIZE_COUNT=6`・デッキ枚数 `DECK_SIZE=60` 等）は定数として宣言する
- 局面評価をベクトル化する場合は NumPy でまとめて計算し、ホットパスでの Python ループ・動的確保を避ける
- Use `pathlib.Path` for file paths

```python
# GOOD: 例外時も必ず合法手を返す（クラッシュ＝敗北を避ける）
def agent(obs_dict: dict) -> list[int]:
    legal_options = obs_dict["legal_options"]
    try:
        return select_best(obs_dict)
    except Exception:  # noqa: BLE001 — never crash on the ladder
        return [0]  # fall back to the first legal option
```

## Error Handling

- Parallel self-play: `asyncio.gather` or `multiprocessing.Pool`
- Define appropriate exception classes
- Output structured logs
- Use exception chaining (`raise ... from e`)

```python
class ObservationParseError(Exception):
    def __init__(self, reason: str) -> None:
        super().__init__(f"Failed to parse observation: {reason}")
```

## Logging

- Use structured logging with JSON format
- Exclude sensitive information (API tokens)
- Use `logging.getLogger(__name__)`
- NEVER use `print()` for logging (do not pollute stdout, even from the submission entrypoint)

## Lint/Formatting

```bash
uv run ruff format .
uv run ruff check . --fix
uv run mypy .
```

## Code Quality Checklist

- [ ] Code is readable and well-named
- [ ] Functions are small (<50 lines), files are focused (<800 lines)
- [ ] No deep nesting (>4 levels)
- [ ] Proper error handling with exception chaining
- [ ] No `print()` statements — use structured logging
- [ ] No hardcoded values
- [ ] No mutation (immutable patterns used)
- [ ] Type hints for all functions (no `Any`)
- [ ] `ruff format`, `ruff check`, `mypy` pass
