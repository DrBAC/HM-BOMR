from __future__ import annotations
import platform
import queue
import subprocess
import threading


class AudioCues:
    def __init__(self) -> None:
        self._queue: queue.Queue[str | None] = queue.Queue()
        self.enabled = True
        self._is_mac = platform.system() == "Darwin"

        if not self._is_mac:
            try:
                import pyttsx3
                self._engine = pyttsx3.init()
                self._engine.setProperty("rate", 160)
            except Exception:
                self._engine = None

        threading.Thread(target=self._worker, daemon=True).start()

    def announce(self, text: str) -> None:
        if self.enabled:
            self._queue.put(text)

    def shutdown(self) -> None:
        self._queue.put(None)

    def _worker(self) -> None:
        while True:
            item = self._queue.get()
            if item is None:
                break
            if self._is_mac:
                subprocess.Popen(["say", "-r", "160", item]).wait()
            elif hasattr(self, "_engine") and self._engine:
                self._engine.say(item)
                self._engine.runAndWait()
