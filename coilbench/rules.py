"""Original Coil wire format and an independent full-slide replay."""

import re
import subprocess
import tempfile
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHECKER = ROOT / "build" / "coil_check"
DIR = "URDL"


@dataclass(frozen=True)
class Board:
    w: int
    h: int
    cells: str

    def __post_init__(self):
        if (
            min(self.w, self.h) < 1
            or self.w * self.h != len(self.cells)
            or "." not in self.cells
            or set(self.cells) - set(".X")
        ):
            raise ValueError("invalid grid")

    def encode(self):
        return f"x={self.w}&y={self.h}&board={self.cells}"

    @classmethod
    def parse(cls, text):
        m = re.fullmatch(
            r"x=(\d+)&y=(\d+)&board=([X.]+)", text.rstrip("\r\n"), re.ASCII
        )
        if not m:
            raise ValueError("invalid board line")
        return cls(int(m[1]), int(m[2]), m[3])

    def digest(self):
        return sha256(self.encode().encode("ascii")).hexdigest()


def replay(board, answer):
    m = re.fullmatch(r"x=(\d+)&y=(\d+)&path=([URDL]*)", answer.rstrip("\r\n"), re.ASCII)
    if not m:
        raise ValueError("expected one x, y, path line")
    x, y = int(m[1]), int(m[2])
    if x >= board.w or y >= board.h or board.cells[y * board.w + x] != ".":
        raise ValueError("invalid start")
    stride = board.w + 2
    grid = bytearray(b"X" * stride)
    for i in range(0, len(board.cells), board.w):
        grid.extend(b"X" + board.cells[i : i + board.w].encode() + b"X")
    grid.extend(b"X" * stride)
    pos = (y + 1) * stride + x + 1
    delta = dict(zip(DIR, (-stride, 1, stride, -1)))
    remaining = board.cells.count(".") - 1
    grid[pos] = 0
    trail = 0
    for move in m[3]:
        d = delta[move]
        if grid[pos + d] != 46:
            raise ValueError("blocked move")
        while grid[pos + d] == 46:
            pos += d
            grid[pos] = 0
            remaining -= 1
        trail += grid[pos + d] == 0
    if remaining:
        raise ValueError(f"{remaining} unvisited cells")
    return {"slides": len(m[3]), "trail_stops": trail}


def check(board, answer):
    metrics = replay(board, answer)
    with tempfile.TemporaryDirectory() as td:
        a, b = Path(td) / "board", Path(td) / "answer"
        a.write_text(board.encode() + "\n")
        b.write_text(answer.rstrip("\r\n") + "\n")
        r = subprocess.run(
            [CHECKER, a, b], check=False, capture_output=True, timeout=15
        )
        if r.returncode:
            raise ValueError(f"official checker rejected route: {r.stderr[:200]!r}")
    return metrics
