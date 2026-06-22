"""Match dataset: selfplay + Kaggle scraping → unified parquet index.

Public API:
  list_matches, AGENT_REGISTRY, scrape_kaggle
"""

from __future__ import annotations

from dataset.kaggle import ScrapeSpec
from dataset.kaggle import run as scrape_kaggle
from dataset.schema import (
    AgentKaggleMeta,
    AgentSpec,
    AgentTiming,
    MatchRecord,
    MatchSpec,
)
from dataset.selfplay import AGENT_REGISTRY, list_agents, resolve
from dataset.storage import (
    list_matches,
    load_replay_payload,
)

__all__ = [
    "AGENT_REGISTRY",
    "AgentKaggleMeta",
    "AgentSpec",
    "AgentTiming",
    "MatchRecord",
    "MatchSpec",
    "ScrapeSpec",
    "list_agents",
    "list_matches",
    "load_replay_payload",
    "resolve",
    "scrape_kaggle",
]
