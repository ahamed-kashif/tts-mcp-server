"""Retry-path tests for the engine, with gTTS and sleep mocked out (no network)."""

from __future__ import annotations

import pytest
from gtts.tts import gTTSError

from tts_server import engine


class _FakeGTTS:
    """Stand-in for gTTS whose .save() replays a scripted sequence of outcomes."""

    # Class-level script shared across instances within a single test.
    outcomes: list = []
    calls: int = 0

    def __init__(self, *args, **kwargs):
        pass

    def save(self, path):
        idx = type(self).calls
        type(self).calls += 1
        outcome = type(self).outcomes[idx]
        if isinstance(outcome, Exception):
            raise outcome
        # success: simulate writing a file
        with open(path, "wb") as fh:
            fh.write(b"ID3fake-mp3-bytes")


@pytest.fixture(autouse=True)
def _no_sleep(monkeypatch):
    monkeypatch.setattr(engine.time, "sleep", lambda _s: None)


def _install(monkeypatch, outcomes):
    _FakeGTTS.outcomes = outcomes
    _FakeGTTS.calls = 0
    monkeypatch.setattr(engine, "gTTS", _FakeGTTS)


def test_succeeds_first_try(monkeypatch, tmp_path):
    _install(monkeypatch, [None])
    out = engine.synthesize("hi", "en", False, "com", str(tmp_path / "a.mp3"))
    assert out.endswith("a.mp3")
    assert _FakeGTTS.calls == 1


def test_retries_then_succeeds(monkeypatch, tmp_path):
    _install(monkeypatch, [gTTSError("429"), ConnectionError("blip"), None])
    out = engine.synthesize("hi", "en", False, "com", str(tmp_path / "b.mp3"))
    assert out.endswith("b.mp3")
    assert _FakeGTTS.calls == 3  # two failures, third succeeds


def test_fails_after_max_retries(monkeypatch, tmp_path):
    _install(monkeypatch, [gTTSError("x"), gTTSError("y"), gTTSError("z")])
    with pytest.raises(RuntimeError, match="failed after"):
        engine.synthesize("hi", "en", False, "com", str(tmp_path / "c.mp3"))
    assert _FakeGTTS.calls == engine.MAX_RETRIES
