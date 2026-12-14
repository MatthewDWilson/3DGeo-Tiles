# SPDX-License-Identifier: AGPL-3.0-or-later
"""Structured logging (structlog) with secret redaction always on."""

from __future__ import annotations

import logging
import os
import sys
from collections.abc import MutableMapping
from typing import Any

import structlog

from three_dgeo_tiles.display import tilde
from three_dgeo_tiles.secrets import redact


def _redact_processor(
    _logger: Any, _method: str, event_dict: MutableMapping[str, Any]
) -> MutableMapping[str, Any]:
    for key, value in list(event_dict.items()):
        if isinstance(value, str):
            event_dict[key] = tilde(redact(value))
        elif isinstance(value, BaseException):
            event_dict[key] = tilde(redact(repr(value)))
        elif isinstance(value, os.PathLike):
            event_dict[key] = tilde(redact(os.fspath(value)))
    return event_dict


class _CurrentStderr:
    """Writes to whatever ``sys.stderr`` is *now*, so a replaced or closed stream
    (pytest capture, CLI runners) never breaks later log calls."""

    def write(self, text: str) -> int:
        return sys.stderr.write(text)

    def flush(self) -> None:
        sys.stderr.flush()


def configure_logging(level: str = "INFO", *, json: bool = False) -> None:
    """Configure structlog to write to stderr. Safe to call more than once."""
    renderer: Any = (
        structlog.processors.JSONRenderer(sort_keys=True)
        if json
        else structlog.dev.ConsoleRenderer(colors=False)
    )
    structlog.configure(
        processors=[
            structlog.processors.add_log_level,
            structlog.processors.format_exc_info,
            _redact_processor,
            renderer,
        ],
        wrapper_class=structlog.make_filtering_bound_logger(logging.getLevelName(level.upper())),
        logger_factory=structlog.PrintLoggerFactory(file=_CurrentStderr()),  # type: ignore[arg-type]
        cache_logger_on_first_use=False,
    )


def get_logger(name: str | None = None) -> Any:
    return structlog.get_logger(name)
