"""MCP server exposing text-to-speech tools backed by gTTS.

Run directly:   uv run python -m tts_server.server
This module owns the MCP surface (tool schemas, validation, response shaping)
and delegates actual synthesis to :mod:`tts_server.engine`.
"""

from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from . import config
from .engine import synthesize
from .utils import file_size_kb, generate_filename, supported_languages, validate_language

mcp = FastMCP("text-to-speech")


@mcp.tool()
def text_to_speech(
    text: str,
    language: str = config.DEFAULT_LANG,
    slow: bool = False,
    accent: str = config.DEFAULT_ACCENT,
    output_path: str | None = None,
) -> str:
    """Convert text into spoken audio (MP3) using Google TTS (gTTS).

    Args:
        text: The text to speak. Required, must be non-empty.
        language: Language code such as "en", "bn", "es". Defaults to "en".
        slow: Speak more slowly when True.
        accent: Google domain TLD controlling accent for some languages,
            e.g. "com" (US), "co.uk" (UK), "com.au" (AU), "co.in" (India).
        output_path: Where to write the MP3. If omitted, a timestamped file
            is created under the configured output directory.

    Returns:
        A human-readable status string including the saved file path, or an
        "Error: ..." message describing what went wrong.
    """
    if not text or not text.strip():
        return "Error: 'text' is empty. Provide some text to speak."

    if not validate_language(language):
        return (
            f"Error: unsupported language '{language}'. "
            "Call list_languages to see valid codes."
        )

    target = output_path or generate_filename(config.OUTPUT_DIR)

    try:
        saved = synthesize(
            text=text,
            lang=language,
            slow=slow,
            tld=accent,
            output_path=target,
        )
    except RuntimeError as err:
        return f"Error: {err}"
    except Exception as err:  # disk write, invalid path, unexpected gTTS issue
        return f"Error: could not generate speech ({err})."

    return f"Saved {file_size_kb(saved)} KB MP3 to {saved}"


@mcp.tool()
def list_languages() -> str:
    """List the language codes and names supported for text_to_speech."""
    langs = supported_languages()
    return "\n".join(f"{code}: {name}" for code, name in sorted(langs.items()))


def main() -> None:
    """Console entry point: start the stdio MCP server."""
    mcp.run()


if __name__ == "__main__":
    main()
