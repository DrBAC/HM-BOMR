from __future__ import annotations
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from ..models import Session
from .. import storage

BG = "#1a1a2e"
FG = "#e0e0e0"
ACCENT = "#f05e1c"

_FOCUS_LABELS = {
    "upper_body": "Upper Body",
    "core": "Core",
    "legs": "Legs",
    "full_body": "Full Body",
}


class ReviewFrame(ttk.Frame):
    def __init__(self, parent: tk.Misc, app, session: Session) -> None:
        super().__init__(parent)
        self._app = app
        self._session = session
        self._node_map: dict[str, tuple[int, int]] = {}
        self._build()

    def _build(self) -> None:
        # Header row
        top = ttk.Frame(self)
        top.pack(fill="x", padx=16, pady=(14, 4))
        ttk.Button(top, text="<  Back", command=self._app.show_input).pack(side="left")
        ttk.Label(top, text=self._session.name,
                  font=("Helvetica", 14, "bold")).pack(side="left", padx=12)

        mins = self._session.total_seconds() // 60
        ttk.Label(
            self,
            text=f"~{mins} min  •  {len(self._session.blocks)} block(s)  •  double-click to edit",
            foreground="#777", font=("Helvetica", 10),
        ).pack(anchor="w", padx=20, pady=(0, 6))

        # Tree
        tree_frame = ttk.Frame(self)
        tree_frame.pack(fill="both", expand=True, padx=16)

        self._tree = ttk.Treeview(
            tree_frame, columns=("detail",),
            show="tree headings", selectmode="browse",
        )
        self._tree.heading("#0", text="Exercise")
        self._tree.heading("detail", text="Work / Rest")
        self._tree.column("#0", width=270)
        self._tree.column("detail", width=170)

        sb = ttk.Scrollbar(tree_frame, orient="vertical", command=self._tree.yview)
        self._tree.configure(yscrollcommand=sb.set)
        self._tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        self._populate_tree()
        self._tree.bind("<Double-1>", self._edit_item)

        # Buttons
        btn_frame = ttk.Frame(self)
        btn_frame.pack(pady=14)
        ttk.Button(btn_frame, text="Save", command=self._save).pack(side="left", padx=6)
        ttk.Button(btn_frame, text="Delete", command=self._delete).pack(side="left", padx=6)
        ttk.Button(
            btn_frame, text="  Start Workout  ",
            style="Accent.TButton", command=self._start,
        ).pack(side="left", padx=6)

    def _populate_tree(self) -> None:
        self._tree.delete(*self._tree.get_children())
        self._node_map.clear()

        for bi, block in enumerate(self._session.blocks):
            focus = _FOCUS_LABELS.get(block.focus, block.focus)
            bid = self._tree.insert(
                "", "end",
                text=f"  {block.name}",
                values=(f"{focus}  x{block.rounds} rounds",),
                open=True, tags=("block",),
            )
            self._tree.tag_configure("block", font=("Helvetica", 11, "bold"))

            for mi, mov in enumerate(block.movements):
                iid = self._tree.insert(
                    bid, "end",
                    text=f"    {mov.name}",
                    values=(f"{mov.work_seconds}s on / {mov.rest_seconds}s off",),
                )
                self._node_map[iid] = (bi, mi)

    def _edit_item(self, _event=None) -> None:
        sel = self._tree.selection()
        if not sel or sel[0] not in self._node_map:
            return
        bi, mi = self._node_map[sel[0]]
        mov = self._session.blocks[bi].movements[mi]

        new_name = simpledialog.askstring(
            "Edit Name", "Exercise name:", initialvalue=mov.name, parent=self,
        )
        if new_name and new_name.strip():
            mov.name = new_name.strip()

        new_work = simpledialog.askinteger(
            "Work Duration", "Work seconds:",
            initialvalue=mov.work_seconds, minvalue=10, maxvalue=180, parent=self,
        )
        if new_work:
            mov.work_seconds = new_work

        new_rest = simpledialog.askinteger(
            "Rest Duration", "Rest seconds:",
            initialvalue=mov.rest_seconds, minvalue=5, maxvalue=90, parent=self,
        )
        if new_rest:
            mov.rest_seconds = new_rest

        self._populate_tree()

    def _save(self) -> None:
        storage.save(self._session)
        messagebox.showinfo("Saved", f'"{self._session.name}" saved.')

    def _delete(self) -> None:
        if messagebox.askyesno("Delete", f'Delete "{self._session.name}"?'):
            storage.delete(self._session.name)
            self._app.show_input()

    def _start(self) -> None:
        self._app.show_timer(self._session)
