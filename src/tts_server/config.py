"""Environment-driven configuration for the TTS MCP server.

All settings have sensible defaults so the server runs with zero configuration.
Override any of them via environment variables (e.g. in the MCP client's
``env`` block or a local ``.env`` file).
"""

from __future__ import annotations

import os

from dotenv import load_dotenv

# Load a local .env if present; real environment variables still take precedence.
load_dotenv()


def _get_float(name: str, default: float) -> float:
    raw = os.environ.get(name)
    if raw is None or raw.strip() == "":
        return default
    try:
        return float(raw)
    except ValueError:
        return default


def _get_int(name: str, default: int) -> int:
    raw = os.environ.get(name)
    if raw is None or raw.strip() == "":
        return default
    try:
        return int(raw)
    except ValueError:
        return default


# Where generated MP3 files are written when no explicit output_path is given.
OUTPUT_DIR: str = os.environ.get("TTS_OUTPUT_DIR", "./output")

# Retry behaviour for transient gTTS / network failures.
MAX_RETRIES: int = max(1, _get_int("TTS_MAX_RETRIES", 3))
RETRY_BACKOFF: float = max(0.0, _get_float("TTS_RETRY_BACKOFF", 1.0))

# Defaults applied when the caller omits these arguments.
DEFAULT_LANG: str = os.environ.get("TTS_DEFAULT_LANG", "en")
DEFAULT_ACCENT: str = os.environ.get("TTS_DEFAULT_ACCENT", "com")
