"""提出前検証の共通例外。"""

from __future__ import annotations


class ValidationError(RuntimeError):
    """ローカル検証に失敗したときに投げる例外。"""
