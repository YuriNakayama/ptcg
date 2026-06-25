"""Dragapult ex (Phantom Dive) agent package.

`agent` is intentionally NOT re-exported here: importing it pulls in `cg.api`
(which loads the native engine), so the pure helpers (`scoring`, `cards`,
`deck`) would become un-importable on hosts without the engine. Import the
entrypoint directly: `from baseline.agent import agent`.
"""
