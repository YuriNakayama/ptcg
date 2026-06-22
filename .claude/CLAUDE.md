# Kaggle PTCG: Pokémon TCG AI Battle Agents

Project for the **Pokémon Trading Card Game AI Battle Challenge** (PTCG ABC, "ポケカ ABC") on Kaggle — co-hosted by Kaggle, The Pokémon Company, the Matsuo Institute (University of Tokyo) and HEROZ. We develop an **AI training agent** that plays full Standard-format Pokémon TCG matches on the `cabt` engine (built on `kaggle-environments`) and climbs the automated rating ladder. See [`docs/competition/abstract.md`](../docs/competition/abstract.md) for the full competition spec.

Pokémon TCG is an **imperfect-information game**: the opponent's hand, the deck order, and the prize layout are all hidden. The core difficulty is deciding well under uncertainty — forward planning, real-time adaptation, and never crashing within the per-move time budget.

## Agent Pipeline

The engine drives one entry point, `agent(obs_dict) -> list[int]`, called once per decision:

1. **Observation** (`obs_dict`): game logs, current board state, and a list of **legal options** — the engine only ever presents legal moves.
2. **State featurization**: parse board / hand / bench / prizes / discard from the observation.
3. **Policy** (rule-based / imitation / learned model): score the legal options.
4. **Action selection**: return the **indices** of the chosen option(s) into the legal-option list. (For deck selection the agent returns 60 card IDs.)
5. The `cabt` engine applies the move and advances the match.

> The agent must **never crash** — always return a legal fallback — and must respect the per-move time limit (max 10 minutes per player per match; timeout = loss).

## Technology Stack

- **Language**: Python 3.13
- **Engine**: `cabt` (Pokémon TCG battle simulator) on `kaggle-environments`
- **ML**: PyTorch
- **Testing**: Pytest, Ruff, Mypy
- **Package Management**: UV

## Folder Structure

```
backend/                Python implementation (pyproject.toml / uv.lock live here)
  src/                  Shared dev libs (submit, dataset, evaluate, simulate, utils, gpu/{vast,runpod,kaggle})
  pipeline/             Agent families only: rulebase / imitation / reinforce (reinforce/_bench は dev-only ベンチ)
  tests/                Pytest unit tests
infra/                  Terraform-based infrastructure (AWS, etc.)
data/                   4 layers (lake / processed / mart / output) (gitignored, symlinked to the main repo, DVC-managed)
  lake/                 Raw data (selfplay matches, kaggle_episodes, etc.)
  processed/            Pre-processed data
  mart/                 Curated data for training/evaluation (e.g. imitation/case1/train.parquet)
  output/               Generated artifacts (Vast.ai / RunPod GPU training models / Kaggle submission tar.gz + history / ablation aggregates)
dev/                    Development scripts (each cd's into backend and runs uv internally)
docs/
  competition/          Competition spec summaries (abstract.md, etc.)
  experiment/           Experiment plans and results — see `.claude/rules/docs.md` for naming
  plans/                Feature plans (one directory per feature, phases 00 → 06)
```

`uv run ...` is expected to run under `backend/`. From the repo root, use `dev/*` or `cd backend` first. See [`.claude/rules/command.md`](rules/command.md) for the command catalog (DVC, Vast.ai, RunPod, Kaggle submission policy).

## Submission

A submission is a `tar.gz` with **`main.py` at the top level** (not nested) plus **`deck.csv`** (the 60-card deck) and the engine folder. Build it from a `pipeline/<family>/case<N>/` directory; only cards from the organizer-designated card list are legal. Up to **5 submissions/day**; the **latest 2** are scored on the ladder.

## Glossary

| Term | Description |
|------|-------------|
| PTCG ABC | Pokémon Trading Card Game AI Battle Challenge — Kaggle simulation competition (imperfect-information card game) |
| cabt | The official Pokémon TCG battle engine the matches run on (built for `kaggle-environments`) |
| `obs_dict` | Per-turn observation: game logs, board state, and the list of legal options |
| Legal options | The moves the engine offers this turn; the agent returns indices into this list |
| Deck | A fixed 60-card deck (`deck.csv`) built from the designated card pool |
| Prize cards | 6 cards each player sets aside; taking all 6 is the primary win condition |
| Knockout (KO) | Reduce an opposing Pokémon's HP to 0 → take prize(s) (1 / 2 / 3 by card type) |
| Rating | Kaggle's automated Elo-style ladder rating; updated by match win/loss |

## Win Conditions (standard Pokémon TCG)

A player wins by (a) taking all **6 prize cards**, (b) **knocking out the opponent's last in-play Pokémon**, or (c) the opponent being **unable to draw** at the start of their turn. KOs award prizes by card type: 1 (regular), 2 (ex / V / VSTAR), 3 (VMAX).

## Rules

| Rule file | Auto-loaded for | When to read manually |
|-----------|----------------|----------------------|
| `.claude/rules/python.md` | `**/*.py`, `**/*.ipynb` | Python language general rules |
| `.claude/rules/backend/pipeline.md` | `backend/pipeline/**` | Case directory layout, experiment discipline, long-running training, evaluation |
| `.claude/rules/backend/submit.md` | `backend/src/submit/**`, `dev/submit` | Kaggle submit structure (main.py entrypoint, deck.csv, relative imports, .submitignore, dry-run) |
| `.claude/rules/backend/tests.md` | `backend/tests/**` | Pytest conventions |
| `.claude/rules/infra.md` | `infra/**` | Terraform / cloud infrastructure (AWS, etc.) |
| `.claude/rules/data.md` | `data/**` | data/ 4-layer structure (lake/processed/mart/output), DVC management, worktree symlink rules |
| `.claude/rules/command.md` | `dev/**` | Command catalog (`dev/*`, DVC, Vast.ai, Kaggle submission policy). Read on demand when running commands |
| `.claude/rules/docs.md` | `docs/**` | Documentation layout (docs/{competition,experiment,plans}) and naming rule |
| `.claude/rules/security.md` | Always loaded | Commits, secrets, CI/CD |

## Response Language And Interface

- Answer user questions concisely, organizing the response as a table, chart, list, short sentence, ASCII art, or similar structured format.
- Keep user-facing replies under 800 characters, excluding tables, charts, code blocks, and ASCII art (which can exceed the limit when needed).
- Use the `AskUserQuestion` tool when asking questions to the user
- Internal reasoning, tool calls, and intermediate notes: English.
- User-facing output (final replies, reports, summaries): Japanese.(全てのユーザー向けの出力は日本語で行うこと)
