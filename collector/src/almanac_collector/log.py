"""Structured logs: one JSON object per line on standard output, for any container platform
to collect (docs/design/0001-initial-design.md, "Logging, monitoring and alerting")."""

from __future__ import annotations

import json
import sys
from datetime import UTC, datetime


def event(name: str, **fields) -> None:
    """Write one log line: the event's name, the time, and `fields`. A field named
    `severity` sets the line's severity, INFO by default."""
    line = {
        "severity": fields.pop("severity", "INFO"),
        "event": name,
        "time": datetime.now(UTC).isoformat(),
        **fields,
    }
    print(json.dumps(line, default=str), file=sys.stdout, flush=True)
