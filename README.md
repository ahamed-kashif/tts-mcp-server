# Text-to-Speech MCP Server

An [MCP](https://modelcontextprotocol.io) server that exposes a **text-to-speech**
tool, powered by the free, no-API-key [`gTTS`](https://pypi.org/project/gTTS/)
library (which wraps Google Translate's internal TTS endpoint).

- **Free** — no API key, no billing, no GCP account.
- **Many languages** — English, Bengali, Spanish, and ~60 more.
- **File output** — saves an MP3 and returns its path.
- **Resilient** — retries transient/rate-limit failures with exponential backoff.

> Note: gTTS uses an *undocumented* Google endpoint. It requires internet access
> and can rate-limit or change without notice — great for personal/internal use,
> less suited to high-volume production. The engine is isolated in `engine.py` so
> it can be swapped for Google Cloud TTS or an offline engine later.

## Requirements

- [uv](https://docs.astral.sh/uv/)
- Python 3.12 (uv will provision it)

## Setup

```bash
uv sync
```

This creates `.venv/` and installs the project (and its deps: `gtts`, `mcp`).

Optional configuration — copy `.env.example` to `.env` and edit:

| Variable | Default | Meaning |
|---|---|---|
| `TTS_OUTPUT_DIR` | `./output` | Where MP3s are written when no `output_path` is given |
| `TTS_MAX_RETRIES` | `3` | Max synthesis attempts before failing |
| `TTS_RETRY_BACKOFF` | `1.0` | Base backoff seconds (1s, 2s, 4s, …) |
| `TTS_DEFAULT_LANG` | `en` | Default language code |
| `TTS_DEFAULT_ACCENT` | `com` | Default accent TLD |

## Run

```bash
uv run tts-server
# or
uv run python -m tts_server.server
```

The server speaks MCP over **stdio**.

## Tools

### `text_to_speech`
| Arg | Type | Default | Description |
|---|---|---|---|
| `text` | string | — (required) | Text to speak |
| `language` | string | `en` | Language code (`en`, `bn`, `es`, …) |
| `slow` | boolean | `false` | Speak more slowly |
| `accent` | string | `com` | Accent TLD: `com` (US), `co.uk` (UK), `com.au` (AU), `co.in` (India) |
| `output_path` | string | auto | Output MP3 path; auto-generated under `TTS_OUTPUT_DIR` if omitted |

Returns: `Saved <N> KB MP3 to <path>`, or `Error: <reason>`.

### `list_languages`
No arguments. Returns supported `code: name` pairs.

## Connect to an MCP client

See `claude_desktop_config.example.json`. Add an entry like:

```json
{
  "mcpServers": {
    "text-to-speech": {
      "command": "uv",
      "args": ["--directory", "/abs/path/to/text-to-speech-agent", "run", "tts-server"],
      "env": { "TTS_OUTPUT_DIR": "/abs/path/to/text-to-speech-agent/output" }
    }
  }
}
```

For Claude Code:

```bash
claude mcp add text-to-speech -- uv --directory /abs/path/to/text-to-speech-agent run tts-server
```

## Project layout

```
src/tts_server/
  server.py   # MCP tools, validation, response shaping
  engine.py   # gTTS wrapper + retry/backoff (only file importing gTTS)
  config.py   # env-driven settings
  utils.py    # filename gen, language validation, file sizing
tests/        # unit tests (retry paths, mocked gTTS)
output/       # generated MP3s
```

## Tests

```bash
uv run python -m pytest -q
```
