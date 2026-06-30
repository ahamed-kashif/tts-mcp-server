"""Tool-level tests for server validation and response shaping (synthesis mocked)."""

from __future__ import annotations

from tts_server import server

# @mcp.tool() returns the original callable unchanged, so we can test directly.
text_to_speech = server.text_to_speech
list_languages = server.list_languages


def test_empty_text_rejected():
    assert text_to_speech("   ").startswith("Error:")


def test_unsupported_language_rejected():
    assert text_to_speech("hello", language="zz-not-real").startswith("Error:")


def test_success_path(monkeypatch, tmp_path):
    target = tmp_path / "ok.mp3"

    def fake_synth(text, lang, slow, tld, output_path):
        with open(output_path, "wb") as fh:
            fh.write(b"x" * 2048)  # ~2 KB
        return output_path

    monkeypatch.setattr(server, "synthesize", fake_synth)
    msg = text_to_speech("hello", output_path=str(target))
    assert "Saved" in msg and "ok.mp3" in msg
    assert target.exists()


def test_engine_failure_surfaced(monkeypatch, tmp_path):
    def boom(*a, **k):
        raise RuntimeError("TTS failed after 3 attempt(s): nope")

    monkeypatch.setattr(server, "synthesize", boom)
    msg = text_to_speech("hello", output_path=str(tmp_path / "z.mp3"))
    assert msg.startswith("Error:") and "failed after" in msg


def test_list_languages_includes_english():
    out = list_languages()
    assert "en:" in out
