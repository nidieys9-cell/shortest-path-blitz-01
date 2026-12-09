[![make.fun · u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/nidieys9-cell/shortest-path-blitz-01/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/nidieys9-cell/shortest-path-blitz-01/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

# Shortest Path Blitz: Fastest Solver

Exact shortest-path solver for batches of queries on a directed graph.
Written for the make.fun competition "Shortest Path Blitz: Fastest
Solver Wins".

## What it does

Reads one case from `/input/<id>.in` and writes one answer per query
to `/output/<id>.out`: the least total weight of a directed path from
`s` to `t`, or `-1` when `t` cannot be reached from `s`. Python 3.13,
standard library only, no network, no standard input/output.

Input: first line `N M Q`, then `M` lines `u v w` (directed edge `u -> v`
of weight `w`; parallel edges, self-loops and 0-weight edges allowed),
then `Q` lines `s t`. `s == t` answers `0`. Answers are exact integers
-- never floats -- so totals past 2^53 stay exact.

## Method

Dijkstra's algorithm (binary heap, exact integers), run once per
distinct source among the queries, stopping as soon as every target
asked from that source is settled. Queries are grouped by source and
deduplicated by `(source, target)` pair, so a repeated pair is
answered once.

Two distance-array strategies, picked by size: few sources over the
graph get a fresh distance list per source (a C-speed build, no
per-improvement bookkeeping); many sources over a large graph share
one list and only reset the nodes each search touched. Targets are
flagged in a stamp array, so the hot loop tests a target with one
list read instead of a dict lookup. `M == 0` is a fast path: only
`s == t` answers `0`.

Deliberately not used: 0-1 BFS (weights are arbitrary non-negative
integers, not 0/1), Dial's buckets (measured slower than heapq here,
even on the all-0/1/2-weights case), CSR flat adjacency (index loop
slower than tuple iteration), and zip-based parallel adjacency lists
(slower in the hot loop). See `BUILD_LOG.md` for the variants compared
and the timings.

## Files

- `main.py` — the solver (the entry point).
- `README.md` — this file.
- `LICENSE` — MIT.
- `BUILD_LOG.md` — build log: design rounds, benchmarks, fuzz results.
- `.makefun/owner.json` — the wallet claim file for the entry.

## License

MIT. See `LICENSE`.
