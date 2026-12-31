"""Serialize draft DTOs for synthetic contract tests, not verified saves."""

import json
from dataclasses import asdict

from h3lens.export.model import GameSnapshot


def serialize_draft(snapshot: GameSnapshot) -> str:
    """Return deterministic JSON without granting export authorization."""
    return json.dumps(
        asdict(snapshot), ensure_ascii=False, sort_keys=True, allow_nan=False
    )
