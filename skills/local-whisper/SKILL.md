---
name: local-whisper
description: Local speech-to-text using faster-whisper (CTranslate2). Runs fully offline after model download. High quality transcription with multiple model sizes.
metadata: {"clawdbot":{"emoji":"🎙️","requires":{"bins":["ffmpeg"]}}}
---

# Local Whisper STT

Local speech-to-text using faster-whisper. **Fully offline** after initial model download.

## Usage

```bash
# Basic transcription (outputs to stdout)
~/.workbuddy/skills/local-whisper/scripts/transcribe.py audio.mp3 base zh

# With turbo model and JSON output to file
python ~/.workbuddy/skills/local-whisper/scripts/transcribe.py audio.mp3 turbo zh > output.json 2>progress.log

# Parameters: audio_file model_name language_code
# model_name: tiny, base, small, medium, large-v3, turbo
# language_code: zh (Chinese), en (English), or omit for auto-detect
```

## Models

| Model | Size | Notes |
|-------|------|-------|
| `tiny` | 39M | Fastest |
| `base` | 74M | **Default** |
| `small` | 244M | Good balance |
| `turbo` | 809M | Best speed/quality |
| `medium` | 1.5GB | High accuracy |
| `large-v3` | 1.5GB | Maximum accuracy |

## Output Format

JSON output with segments (timestamped text):
```json
{
  "text": "Full transcription text...",
  "language": "zh",
  "segments": [
    {"start": 0.28, "end": 1.2, "text": "First segment"},
    {"start": 1.2, "end": 2.92, "text": "Second segment"}
  ]
}
```

Progress is written to stderr.

## Setup

Requires Python 3.12+ with faster-whisper:

```bash
pip install faster-whisper
pip install torch --index-url https://download.pytorch.org/whl/cpu
```

For users in China, set the Hugging Face mirror before running:
```bash
export HF_ENDPOINT=https://hf-mirror.com
```

Or add `os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'` at the top of the script.

## Notes

- Uses faster-whisper (CTranslate2 backend) instead of OpenAI's whisper for better performance
- Models are auto-downloaded from Hugging Face Hub on first use
- CPU-only mode with int8 quantization
- Progress output goes to stderr, JSON result to stdout
