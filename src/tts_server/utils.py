"""Small pure helpers: filename generation, language validation, file sizing.

Kept free of MCP and gTTS-network concerns so they're trivially unit-testable.
"""

from __future__ import annotations

import os
import time

from gtts.lang import tts_langs


def supported_languages() -> dict[str, str]:
    """Return a mapping of supported ``code -> language name`` from gTTS."""
    return tts_langs()


def validate_language(code: str) -> bool:
    """Return True if ``code`` is a language gTTS supports."""
    return code in supported_languages()


def generate_filename(output_dir: str) -> str:
    """Build a unique timestamped MP3 path under ``output_dir``.

    Uses nanosecond precision to avoid collisions on rapid successive calls.
    """
    os.makedirs(output_dir, exist_ok=True)
    stamp = time.strftime("%Y%m%d_%H%M%S")
    unique = time.time_ns() % 1_000_000
    return os.path.join(output_dir, f"tts_{stamp}_{unique:06d}.mp3")


def file_size_kb(path: str) -> int:
    """Return the size of ``path`` in whole kilobytes (0 if missing)."""
    try:
        return os.path.getsize(path) // 1024
    except OSError:
        return 0
