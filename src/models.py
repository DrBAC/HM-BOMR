from __future__ import annotations
from typing import Literal
from pydantic import BaseModel


class Movement(BaseModel):
    name: str
    description: str
    work_seconds: int = 60
    rest_seconds: int = 30


class Block(BaseModel):
    name: str
    focus: Literal["upper_body", "core", "legs", "full_body"]
    rounds: int = 3
    movements: list[Movement]


class Session(BaseModel):
    name: str
    description: str
    blocks: list[Block]

    def total_seconds(self) -> int:
        return sum(
            (m.work_seconds + m.rest_seconds) * b.rounds
            for b in self.blocks
            for m in b.movements
        )

    def movement_sequence(self) -> list[tuple[str, Movement, int, int]]:
        """Flat list of (block_name, movement, current_round, total_rounds)."""
        seq = []
        for block in self.blocks:
            for round_num in range(1, block.rounds + 1):
                for movement in block.movements:
                    seq.append((block.name, movement, round_num, block.rounds))
        return seq
