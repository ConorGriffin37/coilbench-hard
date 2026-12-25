# Coilbench Hard · solver challenge

Coilbench Hard is an independent extension of Adam Miller's [Coilbench](https://github.com/adum/coilbench). Its 298 new Mortal Coil puzzles test how well frontier AI models can design algorithms that work across unfamiliar boards.

The challenge retains the original puzzle rules, input format and solution checker.

Build a general solver for Mortal Coil. Supply an executable named `run_solver`. It will run in a fresh working directory for each board. Locate resources relative to your executable. Read one line on standard input and write one answer line on standard output. Use stderr for diagnostics. Exit successfully on a solution.

## Rules

Pick any open starting square and mark it visited. Slide up, right, down or left until the next square is outside the grid, a wall or already visited. Mark every crossed square visited. Each slide must move at least one square. Win by visiting every open square exactly once. All inputs have a solution. Any legal solution is accepted.

The board line gives width, height and row-major cells. A period is open and an uppercase X is a wall. Answer coordinates start at zero in the top left, with x increasing to the right and y increasing downwards.

```text
x=3&y=3&board=X.......X
```

One valid answer is

```text
x=1&y=0&path=RDLDR
```

## Evaluation

The local runner uses Python 3.10+, Make and a C compiler on macOS or Linux. Build your solver before timing. Use a fresh output filename on every run.

```sh
make
./run_solver < levels/1 > answer.txt
build/coil_check levels/1 answer.txt
python3 -m coilbench.bench --solver ./run_solver --seconds 1 --ids 1 2 3 --output sample.jsonl
python3 -m coilbench.bench --solver ./run_solver --seconds 60 --output full.jsonl
```

The [levels](levels/) directory contains 298 square boards numbered 1 through 298. Side lengths range from 64 to 2000 cells. IDs have no difficulty ordering.

Each board earns one point for a valid answer within the wall-clock limit. The limit includes startup, preprocessing and output. Verification happens after timing. The runner reports the number and percentage solved overall and for each board size. Every board counts equally in the overall score. A run with `--ids` reports only the selected boards.

### Comparing releases

The 298-board release keeps levels 1–290 unchanged and appends levels 291–298. A full run reports the previous 290 and the eight additions separately alongside the overall score. Compare earlier submissions on the same 290 levels at the same time limit. For a run on just the additions, use `--ids 291 292 293 294 295 296 297 298`.

For a one-shot trial, submit one frozen solver before seeing evaluation results. The evaluator will use additional unseen boards and isolated working directories. Use only the supplied board as puzzle input. Precomputed answers, instance lookups, external services, and using test-set assets during solving are out of scope.

## License

The [MIT License](LICENSE) covers Coilbench Hard's original benchmark code and puzzle collection.

The [C solution checker](third_party/coilbench/check.c) comes from Coilbench and retains [Adam Miller's 2025 copyright notice and MIT license](third_party/coilbench/LICENSE).
