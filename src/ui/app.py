from __future__ import annotations
import tkinter as tk
from tkinter import ttk
from ..audio import AudioCues
from ..models import Session

BG = "#1a1a2e"
FG = "#e0e0e0"
ACCENT = "#f05e1c"


def apply_style(root: tk.Tk) -> None:
    style = ttk.Style(root)
    style.theme_use("clam")
    style.configure(".", background=BG, foreground=FG, font=("Helvetica", 12))
    style.configure("TFrame", background=BG)
    style.configure("TLabel", background=BG, foreground=FG)
    style.configure("TButton", background="#2d2d4e", foreground=FG, padding=8)
    style.map("TButton", background=[("active", "#3d3d5e")])
    style.configure("Accent.TButton", background=ACCENT, foreground="white", padding=10)
    style.map("Accent.TButton", background=[("active", "#d04e10")])
    style.configure("TSeparator", background="#2d2d4e")
    style.configure(
        "Treeview",
        background="#2a2a4e", foreground=FG,
        fieldbackground="#2a2a4e", rowheight=28,
    )
    style.configure("Treeview.Heading", background="#3a3a5e", foreground=FG)
    style.configure(
        "TProgressbar",
        troughcolor="#2a2a4e", background=ACCENT, thickness=6,
    )


class App:
    def __init__(self) -> None:
        self.root = tk.Tk()
        self.root.title("HM-BOMR")
        self.root.configure(bg=BG)
        self.root.resizable(False, False)
        apply_style(self.root)

        self.audio = AudioCues()
        self._frame: ttk.Frame | None = None
        self.show_input()

    def _swap(self, frame: ttk.Frame) -> None:
        if self._frame:
            self._frame.destroy()
        self._frame = frame
        frame.pack(fill="both", expand=True)

    def show_input(self) -> None:
        from .input_frame import InputFrame
        self.root.geometry("500x600")
        self._swap(InputFrame(self.root, self))

    def show_review(self, session: Session) -> None:
        from .review_frame import ReviewFrame
        self.root.geometry("500x620")
        self._swap(ReviewFrame(self.root, self, session))

    def show_timer(self, session: Session) -> None:
        from .timer_frame import TimerFrame
        self.root.geometry("400x580")
        self._swap(TimerFrame(self.root, self, session))

    def run(self) -> None:
        self.root.mainloop()
        self.audio.shutdown()
