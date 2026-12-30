"""Run trusted solvers from fresh working directories with an external deadline."""

import argparse
import json
import math
import os
import platform
import signal
import subprocess
import tempfile
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
from time import perf_counter

from .rules import ROOT, Board, check

BOARD_COUNT = 322
PREVIOUS_COUNT = 319


def run(exe, board, budget):
    data = (board.encode() + "\n").encode()
    with tempfile.TemporaryDirectory() as td:
        t = perf_counter()
        proc = subprocess.Popen(
            [str(exe)],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            cwd=td,
            start_new_session=True,
        )
        try:
            out, _ = proc.communicate(
                data, timeout=max(0.001, budget - (perf_counter() - t))
            )
        except subprocess.TimeoutExpired:
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except PermissionError:
                # Some hosts only allow signalling the direct child.
                proc.kill()
            except ProcessLookupError:
                pass
            # An inherited pipe held by a grandchild cannot hold up scoring.
            for pipe in (proc.stdin, proc.stdout, proc.stderr):
                pipe.close()
            proc.wait()
            return {"status": "timeout", "ms": round((perf_counter() - t) * 1000, 3)}
        elapsed = perf_counter() - t
    result = {"ms": round(elapsed * 1000, 3), "exit": proc.returncode}
    if elapsed > budget or proc.returncode == 124:
        result["status"] = "timeout"
    elif proc.returncode:
        result["status"] = "error"
    else:
        try:
            check(board, out.decode("ascii"))
            result["status"] = "solved"
            result["answer_hash"] = sha256(out.strip()).hexdigest()
        except ValueError:
            result["status"] = "invalid"
    return result


def report(rows, *, complete_release=False):
    def coverage(label, subset):
        solved = sum(row["status"] == "solved" for row in subset)
        print(f"{label}   {solved}/{len(subset)} solved ({solved / len(subset):.2%})")

    coverage("Overall", rows)
    if complete_release:
        coverage("Previous release", rows[:PREVIOUS_COUNT])
        coverage("Additions", rows[PREVIOUS_COUNT:])
    groups = defaultdict(list)
    for row in rows:
        size = row["size"]
        width, height = (size, size) if isinstance(size, int) else size
        groups[width, height].append(row)
    for (width, height), subset in sorted(groups.items()):
        coverage(f"{width} x {height}", subset)
    print("Outcomes", dict(Counter(row["status"] for row in rows)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("corpus", type=Path, nargs="?", default=ROOT / "levels")
    p.add_argument("--output", type=Path, required=True)
    p.add_argument(
        "--solver", type=Path, required=True, help="executable reading stdin"
    )
    p.add_argument("--seconds", type=float, default=1)
    p.add_argument("--jobs", type=int, default=1)
    p.add_argument("--ids", nargs="+")
    args = p.parse_args()
    if not math.isfinite(args.seconds) or args.seconds <= 0 or args.jobs <= 0:
        p.error("use positive budgets and jobs")
    exe = args.solver.resolve()
    if not args.corpus.is_dir():
        p.error("expected a directory of numbered boards")
    items = sorted(
        (
            path
            for path in args.corpus.iterdir()
            if path.name.isdecimal() and path.is_file()
        ),
        key=lambda path: int(path.name),
    )
    if not items:
        p.error("no numbered boards found")
    if args.corpus.resolve() == (ROOT / "levels").resolve() and [
        path.name for path in items
    ] != [str(i) for i in range(1, BOARD_COUNT + 1)]:
        p.error(f"expected the complete collection of {BOARD_COUNT} numbered boards")
    if args.ids:
        wanted = set(args.ids)
        items = [path for path in items if path.name in wanted]
        if len(items) != len(wanted):
            p.error("unknown board id")
    boards = [(path.name, Board.parse(path.read_text())) for path in items]
    meta = {
        "seconds": args.seconds,
        "jobs": args.jobs,
        "executables": {"submission": sha256(exe.read_bytes()).hexdigest()},
        "machine": platform.machine(),
        "system": platform.system(),
        "cases": len(items),
    }
    args.output.parent.mkdir(exist_ok=True, parents=True)

    def trial(item):
        number, board = item
        return {
            "id": number,
            "size": board.w if board.w == board.h else [board.w, board.h],
            "sha256": board.digest(),
            "solver": "submission",
            **run(exe, board, args.seconds),
        }

    rows = []
    with args.output.open("x") as f, ThreadPoolExecutor(args.jobs) as pool:
        print(json.dumps({"meta": meta}), file=f, flush=True)
        for i, row in enumerate(pool.map(trial, boards), 1):
            rows.append(row)
            print(json.dumps(row), file=f, flush=True)
            if i % 100 == 0:
                print(f"{i}/{len(items)} runs", flush=True)
    report(
        rows,
        complete_release=(
            args.corpus.resolve() == (ROOT / "levels").resolve()
            and len(rows) == BOARD_COUNT
        ),
    )
    if any(row["status"] in ("invalid", "error") for row in rows):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
