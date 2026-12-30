# Coilbench Hard · solver challenge

Coilbench Hard is an independent extension of Adam Miller's [Coilbench](https://github.com/adum/coilbench). Its 322 Mortal Coil puzzles test how well frontier AI models can design algorithms that work across unfamiliar boards.

The challenge retains the original puzzle rules, input format and solution checker.

Build a general solver for Mortal Coil. Supply an executable named `run_solver`. It will run in a fresh working directory for each board. Locate resources relative to your executable. Read one line on standard input and write one answer line on standard output. Use stderr for diagnostics. Exit successfully on a solution.

## Rules

Pick any open starting square and mark it visited. Slide up, right, down or left until the next square is outside the grid, a wall or already visited. Mark every crossed square visited. Each slide must move at least one square. Win by visiting every open square exactly once. All inputs have a solution. Any legal solution is accepted.

Boards can be square or rectangular. The board line gives width (`x`), height (`y`) and row-major cells. A period is open and an uppercase X is a wall. Answer coordinates start at zero in the top left, with x increasing to the right and y increasing downwards.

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

The [levels](levels/) directory contains 322 boards. Levels 1–319 are squares with side lengths from 64 to 2000 cells. Levels 320–322 are rectangles with one side of 1909 cells and the other of 1994. Read both dimensions from each input. IDs have no difficulty ordering.

To test a separate collection, pass a directory of numbered boards as the first argument to the runner. It groups results by width and height, so a 4 × 3 input and a 3 × 4 input have separate rows. In the JSONL output, `size` is the side length for a square and `[width, height]` for a rectangle.

Each board earns one point for a valid answer within the wall-clock limit. The limit includes startup, preprocessing and output. Verification happens after timing. The runner reports the number and percentage solved overall and for each board size. Every board counts equally in the overall score. A run with `--ids` reports only the selected boards.

### Comparing releases

The 322-board release preserves levels 1–319 byte for byte and appends levels 320–322. A full run reports the overall score, the previous 319 levels and the three additions separately. For comparisons with earlier submissions, use the score on levels 1–319 at the same time limit.

To run just the additions, use

```sh
python3 -m coilbench.bench --solver ./run_solver --seconds 60 --ids 320 321 322 --output additions.jsonl
```

For a one-shot trial, submit one frozen solver before seeing evaluation results. The evaluator will use additional unseen boards and isolated working directories. Use only the supplied board as puzzle input. Precomputed answers, instance lookups, external services, and using test-set assets during solving are out of scope.

## License

The [MIT License](LICENSE) covers Coilbench Hard's original benchmark code and puzzle collection.

The [C solution checker](third_party/coilbench/check.c) comes from Coilbench and retains [Adam Miller's 2025 copyright notice and MIT license](third_party/coilbench/LICENSE).
