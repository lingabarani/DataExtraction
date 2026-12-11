"""Structured JSON logging that emits only explicitly permitted metadata."""

import json
import logging
import re
from collections.abc import Mapping
from math import isfinite
from typing import Any

_IDENTIFIER_KEYS = frozenset({"request_id", "trace_id", "correlation_id", "job_id"})
_OPAQUE_ID = re.compile(
    r"(?:[0-9a-fA-F]{32}|[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12})\Z"
)
_SAFE_EVENT_CHARS = frozenset("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_.-")


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        event = getattr(record, "event", None)
        if not isinstance(event, str) or not event or len(event) > 128 or not set(event) <= _SAFE_EVENT_CHARS:
            event = "unstructured_log"
        payload: dict[str, Any] = {
            "timestamp": self.formatTime(record, "%Y-%m-%dT%H:%M:%S%z"),
            "level": record.levelname,
            "logger": record.name,
            "event": event,
        }
        context = getattr(record, "context", None)
        if isinstance(context, Mapping):
            safe_context: dict[str, str | int | float] = {}
            for key, value in context.items():
                if key in _IDENTIFIER_KEYS and isinstance(value, str) and _OPAQUE_ID.fullmatch(value):
                    safe_context[key] = value
                elif (
                    key == "duration_ms"
                    and isinstance(value, (int, float))
                    and not isinstance(value, bool)
                    and isfinite(value)
                    and value >= 0
                ):
                    safe_context[key] = value
            if safe_context:
                payload["context"] = safe_context
        if record.exc_info and record.exc_info[0] is not None:
            payload["exception_type"] = record.exc_info[0].__name__
        return json.dumps(payload, ensure_ascii=False, separators=(",", ":"))


def configure_json_logging(level: int = logging.INFO) -> None:
    root = logging.getLogger()
    root.setLevel(level)
    if not root.handlers:
        root.addHandler(logging.StreamHandler())
    for handler in root.handlers:
        handler.setFormatter(JsonFormatter())
