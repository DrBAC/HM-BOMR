# Project History

## Session 1 — 2026-05-27

### Background
Started from a voice note / plan document (`plan.md`). The motivation: generating HIIT plans via ChatGPT worked well, but manually entering them into the Interval Timer iOS app was tedious. Goal is to build an app that takes a natural-language workout description, generates a structured plan via LLM, and runs it as a guided timer with audio cues.

### What was done

**Project initialised**
- `uv` used for environment management (`pyproject.toml`, `uv.lock`)
- Dependencies: `anthropic`, `pydantic`
- API key stored in `.env` (git-ignored), loaded automatically by `uv run`
- `CLAUDE.md` written to document architecture and commands for future sessions

**Core modules written (`src/`)**
- `models.py` — Pydantic v2 data models: `Session` → `Block` → `Movement`. `movement_sequence()` flattens the tree into an ordered list for the timer.
- `parser.py` — Claude API integration. Forced tool use (`create_session`) ensures structured JSON output every time. System prompt and tool definition both carry `cache_control: ephemeral` for prompt caching.
- `timer_engine.py` — Background thread timer. Counts down each work/rest interval, fires `on_tick` callbacks every second, announces "3, 2, 1" countdowns. Pause/resume works without clock drift (only spends 1-second budget while not paused).
- `audio.py` — TTS via macOS `say` command (pyttsx3 fallback on other platforms). Queued so announcements never overlap.
- `storage.py` — Saves/loads `Session` objects as JSON files in `~/.hmBOMR/workouts/`.

**UI written (`src/ui/`)**
- `app.py` — Tk root window, dark theme, frame-swap navigation.
- `input_frame.py` — Workout description text box (pre-filled with the original plan prompt), Generate button (LLM call runs in background thread), list of saved workouts.
- `review_frame.py` — Treeview showing blocks and movements. Double-click any row to edit exercise name and work/rest timings. Save, Delete, and Start buttons.
- `timer_frame.py` — Canvas arc countdown ring that depletes as time runs, WORK/REST phase label with colour coding, exercise name, next-exercise hint, overall progress bar, Pause and Stop controls.

### Not yet done
- UI not visually tested end-to-end
- Voice input (mentioned in plan as MVP feature)
- Completed session history / log
- iOS target (future, post-Python MVP)

---

## Session 2 — 2026-06-04

### Issues hit and fixes applied

**Tkinter not found**
- Error: `ModuleNotFoundError: No module named '_tkinter'`
- Cause: Homebrew Python 3.14 doesn't bundle Tk by default.
- Fix: `brew install python-tk@3.14`

**`.env` not loaded**
- Error: `Could not resolve authentication method` — API key not found.
- Cause: `uv run` does not auto-load `.env` without `--env-file`. Previous assumption was wrong.
- Fix: added `python-dotenv` (`uv add python-dotenv`); `main.py` now calls `load_dotenv()` before anything else.

**Insufficient API credits**
- Error: HTTP 400 — credit balance too low.
- Fix needed: top up at console.anthropic.com → Billing. No code change required.

### State at end of session
- All code is written and structurally sound.
- Environment and `.env` loading are correctly wired up.
- App cannot be fully tested until API credits are added.
- No further code changes were made.

### Next steps when resuming
1. Add credits at console.anthropic.com → Billing.
2. Run `uv run main.py` and test the full flow: describe workout → Generate → Review → Start timer.
3. Check UI layout — it hasn't been visually tested yet; expect minor tweaks needed.
4. Consider voice input as the next feature once the core loop is validated.
