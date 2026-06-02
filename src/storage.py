from __future__ import annotations
from pathlib import Path
from .models import Session

_STORE = Path.home() / ".hmBOMR" / "workouts"


def _safe_name(name: str) -> str:
    return "".join(c if c.isalnum() or c in " _-" else "_" for c in name).strip()


def save(session: Session) -> None:
    _STORE.mkdir(parents=True, exist_ok=True)
    (_STORE / f"{_safe_name(session.name)}.json").write_text(
        session.model_dump_json(indent=2)
    )


def load_all() -> list[Session]:
    if not _STORE.exists():
        return []
    sessions = []
    for p in sorted(_STORE.glob("*.json")):
        try:
            sessions.append(Session.model_validate_json(p.read_text()))
        except Exception:
            pass
    return sessions


def delete(name: str) -> None:
    (_STORE / f"{_safe_name(name)}.json").unlink(missing_ok=True)
