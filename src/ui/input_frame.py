from __future__ import annotations
import threading
import tkinter as tk
from tkinter import ttk, messagebox
from .. import storage
from ..parser import parse_workout

BG = "#1a1a2e"
FG = "#e0e0e0"
ACCENT = "#f05e1c"

_PLACEHOLDER = (
    "3x per week, 45 min HIIT. Upper body focus (shoulders, chest, arms), "
    "some core, minimal legs. Equipment: 10kg dumbbells and 20kg kettlebell. "
    "No bench. 60s on / 30s off intervals."
)


class InputFrame(ttk.Frame):
    def __init__(self, parent: tk.Misc, app) -> None:
        super().__init__(parent)
        self._app = app
        self._build()
        self._refresh_saved()

    def _build(self) -> None:
        ttk.Label(self, text="HM-BOMR", font=("Helvetica", 24, "bold"),
                  foreground=ACCENT).pack(pady=(20, 2))
        ttk.Label(self, text="AI-powered HIIT Timer",
                  font=("Helvetica", 11), foreground="#888").pack(pady=(0, 16))

        ttk.Label(self, text="Describe your workout:").pack(anchor="w", padx=24)

        self._text = tk.Text(
            self, height=8, width=52, wrap="word",
            bg="#2a2a4e", fg=FG, insertbackground=FG,
            font=("Helvetica", 11), relief="flat", padx=8, pady=8,
        )
        self._text.pack(padx=24, pady=(4, 12))
        self._text.insert("1.0", _PLACEHOLDER)

        self._btn = ttk.Button(
            self, text="Generate Workout",
            style="Accent.TButton", command=self._generate,
        )
        self._btn.pack(pady=(0, 4))

        self._status = ttk.Label(self, text="", foreground="#888",
                                 font=("Helvetica", 10))
        self._status.pack(pady=(0, 8))

        ttk.Separator(self, orient="horizontal").pack(fill="x", padx=24, pady=6)
        ttk.Label(self, text="Saved Workouts",
                  font=("Helvetica", 11, "bold")).pack(anchor="w", padx=24)

        self._listbox = tk.Listbox(
            self, bg="#2a2a4e", fg=FG, selectbackground=ACCENT,
            font=("Helvetica", 11), relief="flat", height=6,
            borderwidth=0, activestyle="none",
        )
        self._listbox.pack(fill="x", padx=24, pady=(4, 2))
        self._listbox.bind("<Double-1>", self._load_selected)

        ttk.Label(self, text="Double-click to load a saved workout",
                  font=("Helvetica", 9), foreground="#555").pack(anchor="w", padx=24)

    def _refresh_saved(self) -> None:
        self._saved = storage.load_all()
        self._listbox.delete(0, "end")
        for s in self._saved:
            mins = s.total_seconds() // 60
            self._listbox.insert("end", f"  {s.name}  (~{mins} min)")

    def _load_selected(self, _event=None) -> None:
        idx = self._listbox.curselection()
        if idx:
            self._app.show_review(self._saved[idx[0]])

    def _generate(self) -> None:
        desc = self._text.get("1.0", "end").strip()
        if not desc:
            messagebox.showwarning("Empty", "Please describe your workout first.")
            return
        self._btn.configure(state="disabled")
        self._status.configure(text="Generating workout plan…")
        threading.Thread(target=self._do_parse, args=(desc,), daemon=True).start()

    def _do_parse(self, desc: str) -> None:
        try:
            session = parse_workout(desc)
            self._app.root.after(0, self._on_success, session)
        except Exception as e:
            self._app.root.after(0, self._on_error, str(e))

    def _on_success(self, session) -> None:
        self._btn.configure(state="normal")
        self._status.configure(text="")
        self._app.show_review(session)

    def _on_error(self, msg: str) -> None:
        self._btn.configure(state="normal")
        self._status.configure(text="Error — check ANTHROPIC_API_KEY and retry")
        messagebox.showerror("Error", msg)
