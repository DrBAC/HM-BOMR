from __future__ import annotations
import tkinter as tk
from tkinter import ttk
from ..models import Session
from ..timer_engine import TimerEngine, TimerState

BG = "#1a1a2e"
FG = "#e0e0e0"
WORK_COLOR = "#e94560"
REST_COLOR = "#4a9eff"
ACCENT = "#f05e1c"

_CX, _CY, _R = 150, 150, 110  # canvas arc geometry


class TimerFrame(ttk.Frame):
    def __init__(self, parent: tk.Misc, app, session: Session) -> None:
        super().__init__(parent)
        self._app = app
        self._session = session
        self._engine: TimerEngine | None = None
        self._build()
        self._start_timer()

    # ------------------------------------------------------------------ build

    def _build(self) -> None:
        top = ttk.Frame(self)
        top.pack(fill="x", padx=16, pady=(12, 0))
        ttk.Button(top, text="Stop", command=self._stop).pack(side="left")
        ttk.Label(top, text=self._session.name,
                  font=("Helvetica", 11)).pack(side="left", padx=10)

        self._block_label = ttk.Label(
            self, text="", font=("Helvetica", 10), foreground="#888",
        )
        self._block_label.pack(pady=(10, 0))

        self._phase_label = ttk.Label(self, text="", font=("Helvetica", 14, "bold"))
        self._phase_label.pack(pady=(2, 0))

        self._canvas = tk.Canvas(
            self, width=300, height=300, bg=BG, highlightthickness=0,
        )
        self._canvas.pack(pady=4)

        self._exercise_label = ttk.Label(
            self, text="", font=("Helvetica", 18, "bold"),
        )
        self._exercise_label.pack(pady=(4, 0))

        self._next_label = ttk.Label(
            self, text="", font=("Helvetica", 10), foreground="#888",
        )
        self._next_label.pack(pady=(2, 8))

        self._progress = ttk.Progressbar(self, length=340, mode="determinate")
        self._progress.pack(padx=20, pady=(0, 12))

        self._pause_btn = ttk.Button(self, text="Pause", command=self._toggle_pause)
        self._pause_btn.pack()

        self._draw_arc(0, 1, "work")

    # ------------------------------------------------------------------ timer

    def _start_timer(self) -> None:
        def on_tick(state: TimerState) -> None:
            self._app.root.after(0, self._update, state)

        self._engine = TimerEngine(self._session, on_tick, self._app.audio.announce)
        self._engine.start()

    def _update(self, state: TimerState) -> None:
        if not self.winfo_exists():
            return

        if state.phase == "done":
            self._phase_label.configure(text="COMPLETE", foreground=ACCENT)
            self._exercise_label.configure(text="Well done!")
            self._block_label.configure(text="")
            self._next_label.configure(text="")
            self._draw_arc(1, 1, "work")
            self._progress["value"] = 100
            self._pause_btn.configure(state="disabled")
            return

        color = WORK_COLOR if state.phase == "work" else REST_COLOR
        self._phase_label.configure(text=state.phase.upper(), foreground=color)
        self._block_label.configure(
            text=f"{state.block_name}  •  Round {state.round_num}/{state.round_total}",
        )
        self._exercise_label.configure(text=state.exercise_name)
        self._next_label.configure(
            text=f"Next: {state.next_exercise}" if state.next_exercise else "",
        )
        self._draw_arc(state.seconds_remaining, state.phase_total, state.phase)

        if state.seq_total > 0:
            self._progress["value"] = (state.seq_done / state.seq_total) * 100

    def _draw_arc(self, remaining: int, total: int, phase: str) -> None:
        self._canvas.delete("all")
        color = WORK_COLOR if phase == "work" else REST_COLOR

        # Background ring
        self._canvas.create_oval(
            _CX - _R, _CY - _R, _CX + _R, _CY + _R,
            outline="#2a2a4e", width=14, fill="",
        )
        # Progress arc (counter-clockwise from 12 o'clock = remaining fraction)
        if total > 0:
            extent = (remaining / total) * 359.9  # avoid full-circle artefact at 360
            self._canvas.create_arc(
                _CX - _R, _CY - _R, _CX + _R, _CY + _R,
                start=90, extent=extent,
                outline=color, width=14, style="arc",
            )
        # Countdown number
        self._canvas.create_text(
            _CX, _CY, text=str(remaining),
            font=("Helvetica", 56, "bold"), fill=FG,
        )

    # ------------------------------------------------------------------ controls

    def _toggle_pause(self) -> None:
        if not self._engine:
            return
        is_paused = self._engine.toggle_pause()
        self._pause_btn.configure(text="Resume" if is_paused else "Pause")

    def _stop(self) -> None:
        if self._engine:
            self._engine.stop()
        self._app.show_input()
