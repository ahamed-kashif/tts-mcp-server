"""gTTS synthesis with retry/backoff.

This is the ONLY module that imports gTTS. Everything Google-specific lives
here so the engine can be swapped (e.g. Google Cloud TTS, an offline engine)
without touching the MCP layer.
"""

from __future__ import annotations

import time

from gtts import gTTS
from gtts.tts import gTTSError

from .config import MAX_RETRIES, RETRY_BACKOFF

# Errors worth retrying: transient network blips and Google rate limiting (429),
# which gTTS surfaces as gTTSError. A bad language code is validated upstream in
# server.py, so it should not reach here as a retryable failure.
RETRYABLE_ERRORS = (gTTSError, ConnectionError, TimeoutError)


def synthesize(
    text: str,
    lang: str,
    slow: bool,
    tld: str,
    output_path: str,
) -> str:
    """Synthesize ``text`` to an MP3 at ``output_path`` and return that path.

    Retries transient failures with exponential backoff (RETRY_BACKOFF * 2**n).
    Raises RuntimeError after MAX_RETRIES exhausted attempts.
    """
    last_err: Exception | None = None

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            gTTS(text=text, lang=lang, slow=slow, tld=tld).save(output_path)
            return output_path
        except RETRYABLE_ERRORS as err:
            last_err = err
            if attempt == MAX_RETRIES:
                break
            time.sleep(RETRY_BACKOFF * (2 ** (attempt - 1)))

    raise RuntimeError(
        f"TTS failed after {MAX_RETRIES} attempt(s): {last_err}"
    )
