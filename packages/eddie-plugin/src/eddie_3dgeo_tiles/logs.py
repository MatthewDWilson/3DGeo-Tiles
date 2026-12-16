# SPDX-License-Identifier: AGPL-3.0-or-later
"""Logging with redaction (plan §8.1): EDDIE uses the standard ``logging`` module, so
the plugin does too, with ``key=value`` fields and secrets removed from messages."""

from __future__ import annotations

import logging
import os
import re
from typing import Any

SECRET_NAME = re.compile(r"(KEY|TOKEN|PASSWORD|SECRET)", re.IGNORECASE)
SECRET_QUERY = re.compile(r"(?i)\b(api[_-]?key|key|token|password|secret)=[^&\s\"']+")


def redact(text: str) -> str:
    """Remove the value of every secret-looking environment variable and URL query
    parameter from ``text``."""
    for name, value in os.environ.items():
        if value and len(value) >= 4 and SECRET_NAME.search(name):
            text = text.replace(value, "***")
    return SECRET_QUERY.sub(lambda m: f"{m.group(1)}=***", text)


class _Logger:
    def __init__(self, name: str) -> None:
        self._log = logging.getLogger(name)

    def _emit(self, level: int, event: str, fields: dict[str, Any]) -> None:
        if not self._log.isEnabledFor(level):
            return
        text = " ".join([event, *(f"{k}={v}" for k, v in sorted(fields.items()))])
        self._log.log(level, "%s", redact(text))

    def info(self, event: str, **fields: Any) -> None:
        self._emit(logging.INFO, event, fields)

    def warning(self, event: str, **fields: Any) -> None:
        self._emit(logging.WARNING, event, fields)

    def exception(self, event: str, **fields: Any) -> None:
        self._emit(logging.ERROR, event, fields)


def get_logger(name: str) -> _Logger:
    return _Logger(name)
