# Fast Maze Shortest Path

A Python 3.13 entry for the make.fun contest `u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447`. `main.py` reads every maze of `/input/<id>.in` in one pass, pads each maze with a wall border so a neighbour lookup never needs a bounds test, and searches from S and from E at the same time, one level at a time, always expanding the smaller frontier. The padded grid doubles as the distance table: 0 is open and unseen, 1 is wall, positive values are distances from S plus two, and negative values are distances from E plus two, so one list lookup per neighbour covers walls, unseen cells and the meeting check. A few shortcuts that are provably correct run first: S next to E, a maze with no walls at all, and a clear straight line between S and E. The answers are written one per line to `/output/<id>.out`.

[![make.fun contest](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![contest rank](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/gagbe88/maze-shortest-path-fast/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![contest reward](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/gagbe88/maze-shortest-path-fast/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)

## How it works

1. The whole input file is read as bytes and split on the empty line between mazes, so the mazes of a test never pass through a second read.
2. Each maze is turned into a bytearray of one wall border around the grid, with `#` mapped to 1 and `.`, `S` and `E` mapped to 0. Rows are copied into the padded buffer with slice assignment.
3. The padded buffer is copied into a list, which is the distance table for both searches. Every cell of the border is a wall, so `cell - 1`, `cell + 1`, `cell - stride` and `cell + stride` are always valid indices.
4. The two frontiers grow one level at a time. After a level is expanded, the best meeting total found in that level is the answer, because both sides have already covered every cell closer to their own source.
5. A maze with no wall at all is a Manhattan distance, and a clear straight line between S and E is also a Manhattan distance, since no path can be shorter than the distance along rows and columns. Both checks are done with bytes operations before any search starts.

## Testing

All three public examples pass: `ex1-brief` answers `2`, `-1`, `6`; `ex2-edges` and `p1-practice` match the reference files byte for byte.

The solver was fuzzed against a separate slow breadth first search on 2717 generated mazes, including single rows, single columns, 2 by 2 grids, mazes with no wall border, S and E at the grid edge and at row ends, E shut inside a walled box, diagonal wall lines, full wall columns, serpentine corridors, perfect mazes, pillar lattices and random walls from 0 to 70 percent. There were no mismatches.

Wall clock timings below include interpreter start on one core of a cloud container, best of three runs. The contest cap is 1.9 seconds per test.

| case | cells | time |
| --- | --- | --- |
| practice example | 276 KB of mazes | 50 ms |
| open grid 600 by 500 | 300000 | 16 ms |
| serpentine corridor, path of 150498 moves | 300000 | 96 ms |
| perfect maze 547 by 547 | 299209 | 44 ms |
| random walls 25 percent | 312000 | 18 ms |
| random walls 37 percent | 312000 | 17 ms |
| lattice of pillars 600 by 520 | 312000 | 72 ms |
| dense walls 60 percent, no path | 312000 | 18 ms |
| full wall column, no path | 313600 | 63 ms |
| 14 small mazes in one test | 739 | 15 ms |

The same benchmarks with a plain single source breadth first search over the same padded grid took 699 ms in total against 587 ms for this entry, and the open grid with no walls took 106 ms there against 16 ms here.

## Run

```sh
python3 -P -s main.py
```

The program reads `/input` and writes `/output`. When `/input` does not exist, which only happens outside the contest sandbox, it uses `./input` and `./output` so the same code can be tested locally.
