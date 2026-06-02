# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**HM-BOMR** is a HIIT workout timer app. The user describes a workout in natural language, the Claude API interprets it into a structured plan, and the app runs a countdown timer with named exercises and audio cues. See [plan.md](plan.md) for the product vision.

## Commands

```bash
# Install / sync dependencies
uv sync

# Run the app (API key is read from .env)
uv run main.py

# Add a new dependency
uv add <package>
```

Set `ANTHROPIC_API_KEY` in `.env` — `uv run` loads it automatically. `.env` is git-ignored.

## Architecture

```
main.py                 → entry point, creates App()
src/
  models.py             → Pydantic models: Session, Block, Movement, TimerState
  parser.py             → Claude API call; returns Session from free-text description
  timer_engine.py       → background-thread timer; fires on_tick/on_audio callbacks
  audio.py              → TTS via macOS `say` (or pyttsx3 fallback on other platforms)
  storage.py            → save/load Sessions as JSON in ~/.hmBOMR/workouts/
  ui/
    app.py              → Tk root window + frame switching (show_input/review/timer)
    input_frame.py      → workout description text box + saved-workouts list
    review_frame.py     → Treeview of blocks/movements; double-click to edit
    timer_frame.py      → canvas arc countdown + phase/exercise labels + pause/stop
```

## Key Domain Concepts

| Term | Meaning |
|------|---------|
| **Session** | A complete single workout (name + list of Blocks) |
| **Block** | A group of movements with a focus area (upper_body/core/legs/full_body) and a repeat count |
| **Movement** | One named exercise with `work_seconds` and `rest_seconds` |
| **movement_sequence()** | Flattened list of `(block_name, Movement, round_num, total_rounds)` — what the timer actually iterates |

## Threading Model

- **Main thread**: Tkinter event loop
- **Parser thread**: one-shot `threading.Thread` fired by the Generate button; posts result back via `root.after(0, ...)`
- **Timer thread**: `TimerEngine._run()` — never touches widgets directly; uses `root.after(0, frame._update, state)` for all UI updates
- **Audio thread**: `AudioCues._worker()` processes a queue of strings, blocking on each `say` call

## LLM Integration

`src/parser.py` forces `tool_choice` so the model always returns a `create_session` tool call, never prose. The system prompt and tool definition are both marked `cache_control: ephemeral` to benefit from prompt caching on repeat calls.

## Pause Behaviour

`TimerEngine._tick()` runs on a 0.05 s sleep loop. It only subtracts from a 1-second budget when `_pause` event is set (running). When cleared (paused), it sleeps but doesn't decrement — so the timer freezes without drifting.
