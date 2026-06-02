from __future__ import annotations
import threading
import time
from dataclasses import dataclass
from typing import Callable, Optional
from .models import Session, Movement


@dataclass
class TimerState:
    phase: str  # "work" | "rest" | "done"
    exercise_name: str
    next_exercise: Optional[str]
    block_name: str
    seconds_remaining: int
    phase_total: int
    round_num: int
    round_total: int
    seq_done: int
    seq_total: int


class TimerEngine:
    def __init__(
        self,
        session: Session,
        on_tick: Callable[[TimerState], None],
        on_audio: Callable[[str], None],
    ) -> None:
        self.session = session
        self.on_tick = on_tick
        self.on_audio = on_audio
        self._stop = threading.Event()
        self._pause = threading.Event()
        self._pause.set()  # set = running, clear = paused

    def start(self) -> None:
        threading.Thread(target=self._run, daemon=True).start()

    def stop(self) -> None:
        self._stop.set()
        self._pause.set()  # unblock any waiting pause

    def toggle_pause(self) -> bool:
        """Toggle pause state. Returns True if now paused."""
        if self._pause.is_set():
            self._pause.clear()
            return True
        else:
            self._pause.set()
            return False

    @property
    def paused(self) -> bool:
        return not self._pause.is_set()

    def _tick(self) -> bool:
        """Sleep exactly 1 second of real workout time, honouring pause. Returns False if stopped."""
        budget = 1.0
        while budget > 0:
            if self._stop.is_set():
                return False
            time.sleep(0.05)
            if self._pause.is_set():  # running — spend budget
                budget -= 0.05
        return True

    def _run(self) -> None:
        seq = self.session.movement_sequence()
        total = len(seq)

        for i, (block_name, movement, rnd, rnd_total) in enumerate(seq):
            if self._stop.is_set():
                return

            next_name = seq[i + 1][1].name if i + 1 < total else None

            self.on_audio(f"Next: {movement.name}")

            self._phase(
                "work", movement.work_seconds, movement.name, next_name,
                block_name, rnd, rnd_total, i, total,
            )

            if self._stop.is_set():
                return

            if movement.rest_seconds > 0:
                self.on_audio(f"Rest. Coming up: {next_name}" if next_name else "Rest")
                self._phase(
                    "rest", movement.rest_seconds, movement.name, next_name,
                    block_name, rnd, rnd_total, i, total,
                )

        if not self._stop.is_set():
            self.on_tick(TimerState("done", "Done!", None, "", 0, 0, 0, 0, total, total))
            self.on_audio("Workout complete. Well done!")

    def _phase(
        self,
        phase: str,
        duration: int,
        exercise: str,
        next_exercise: Optional[str],
        block_name: str,
        rnd: int,
        rnd_total: int,
        seq_done: int,
        seq_total: int,
    ) -> None:
        announced: set[int] = set()

        for remaining in range(duration, 0, -1):
            if self._stop.is_set():
                return

            self.on_tick(
                TimerState(
                    phase=phase,
                    exercise_name=exercise,
                    next_exercise=next_exercise,
                    block_name=block_name,
                    seconds_remaining=remaining,
                    phase_total=duration,
                    round_num=rnd,
                    round_total=rnd_total,
                    seq_done=seq_done,
                    seq_total=seq_total,
                )
            )

            if remaining in (3, 2, 1) and remaining not in announced:
                self.on_audio(str(remaining))
                announced.add(remaining)

            if not self._tick():
                return
