# Build log — shortest-path-blitz-01

Competition: Shortest Path Blitz: Fastest Solver Wins
(slug `u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6`).
Entry: `main.py`, Python 3.13, standard library only, file I/O
(`/input/<id>.in` -> `/output/<id>.out`). Caps: 1.65 s wall on eight
hidden tests, 1.2 s on the edge-graphs test, 0.6 s on the no-edges
test (Python startup included). Reference on the grader: 0.28–0.40 s
on the heavier hidden tests, 0.38 s on the practice test.

All timings below are local (Python 3.12.3 on this VM; no Python 3.13
available locally) and only for relative comparison between variants;
the grader runs about 5–8x slower than a fast laptop. `solve()`
timings are in-process, best of 5 unless stated otherwise, excluding
interpreter startup. Full-process timings include startup. This VM is
noisy (shared CPU), so variant decisions rest on paired runs and a
15-rep head-to-head, not on single numbers.

## Round 1 — correct Dijkstra, per-source grouping

Straightforward correct version: `map(int, data.split())` parse,
list-of-lists adjacency of `(v, w)` tuples, queries grouped by source
and deduplicated by `(source, target)`, one heapq Dijkstra per source
stopping when its last target settles, touched-list reset of the
distance array, `M == 0` fast path. All 4 public examples pass
immediately:

| case | result | in-process | full process |
|---|---|---|---|
| ex1-brief | PASS | <1 ms | 33–41 ms |
| ex2-edges | PASS | <1 ms | 33–37 ms |
| ex3-single | PASS | <1 ms | 33–37 ms |
| p1-practice | PASS | 94 ms | 131–196 ms |

A naive house-reference-shaped baseline (fresh dist list per source,
no dedup, plain heapq) was built for comparison: 84 ms in-process on
p1-practice, faster than round 1's 94 ms -- the touched-list
bookkeeping and dict-pop target handling cost more than they saved
on the 3-source practice test.

## Round 2 — speed optimisation, variants compared

Nine synthetic cases were generated to mirror the hidden tests
(ties with weights 0/1/2, many-sources with 308 sources, repeated
pairs with 50,000 queries over 25 pairs, long chain with weights
10^11–10^12, wide fan-out, road grid, no edges, 220 small edge
graphs, sparse random). Every variant was checked for identical
answers to round 1 on all 10 cases (practice + 9 synthetic).

| variant | idea | suite total (ms) |
|---|---|---|
| v1 | round 1 | ~643 |
| v2a | fresh dist per source + set targets + post-fill | 560 |
| v2b | v1 with unconditional touched append | 573 |
| v2c | v1 with single-op `targets.pop(u, None)` | 587 |
| v2d | CSR flat adjacency, index loop | 600 |
| v2e | slice+zip edge build, parallel lists, zip iteration | 658 |
| v2f | bucketed Dijkstra when max weight <= 2, else v1 path (zip loop) | 643 |
| v2f2 | bucketed Dijkstra with tuple adjacency | 582 |
| **v3** | **v2b + adaptive reset + stamp-array targets + single dist read** | **~554–617** |

Findings:

- Unconditional touched append (v2b) beats the `dist[v] == INF`
  branch on every case: the branch costs more than the extra
  appends and redundant resets.
- Fresh dist lists (v2a) win big on few-source cases (chain 72 vs
  94 ms, practice 77 vs 94 ms) but lose on many-source cases
  (edge graphs 19 vs 11 ms, many-sources 35 vs 32 ms), where
  O(N) per source dominates. v3 picks per case: fresh when
  `len(sources) * N <= 1,000,000`, touched reset otherwise. Every
  hidden test falls far from the boundary (few-source tests are
  <= 60k, many-source tests are >= 3M).
- Stamp-array targets (`mark[u] == token`, one list read per pop)
  replace the dict `in` + `pop` in the hot loop; a single dist
  read per relaxation (`dv = dist[v]`) replaces the double read.
- CSR (v2d) and zip-based parallel lists (v2e) are both slower in
  the hot loop than iterating a list of `(v, w)` tuples.
- Bucketed Dijkstra (v2f/v2f2, Dial-style with a heap of bucket
  distances) does not beat heapq even on the all-0/1/2-weights
  case (ties 67.4 vs 66.7 ms): the dict bookkeeping eats the saved
  heap operations. Dropped. 0-1 BFS was not tried: weights are
  arbitrary non-negative integers, not 0/1.
- Parse is ~18 ms of the ~80 ms practice time (`split` 6 ms +
  `int` conversion 12 ms); no faster stdlib-only parse was found.

Head-to-head, 15 reps each, in-process (all three agree exactly):

| case | v1 best / median | naive-ref best / median | **v3 best / median** |
|---|---|---|---|
| p1-practice | 86.5 / 103.2 ms | 80.7 / 86.2 ms | **75.3 / 80.7 ms** |
| chain | 82.3 / 96.8 ms | 76.3 / 88.5 ms | **71.6 / 86.4 ms** |
| fanout | 97.5 / 103.7 ms | 94.2 / 104.2 ms | **89.1 / 95.6 ms** |

Per-case suite medians for the shipped v3 (best of 5, median of 3
suite runs): chain 82.0, edge_graphs 11.1, fanout 103.4, grid 43.9,
many_sources 31.0, no_edges 0.3, repeated_pairs 112.0, sparse 66.5,
ties 78.7, p1-practice 87.3 ms.

## Final timings (shipped `main.py`)

| case | in-process `solve()` | full process (wall, incl. startup) |
|---|---|---|
| ex1-brief | <1 ms | 41 ms |
| ex2-edges | <1 ms | 33 ms |
| ex3-single | <1 ms | 37 ms |
| p1-practice | 75 ms best (81 ms median) | 118–169 ms |

## Correctness

- 4 public examples: all PASS, byte-identical to the references.
- Fuzz: 4,000 random small graphs (2 seeds x 2,000 cases, N 1–12,
  weights including 0, 1, 2, 10^9, 2^31-1, 2^31, 10^12, 2^53+1,
  self-loops, parallel edges, s==t, repeated queries, M==0),
  checked against Floyd-Warshall with exact integers: 0 failures.
- Structured: long chain with 10^12 weights plus a shortcut, and a
  12,000-node chain whose answer is exactly 11,999,000,000,000,000
  (> 2^53): exact, no float anywhere.
- Big synthetic cases (chain, ties, fanout, sparse): every query
  spot-checked against an independent single-source Dijkstra
  (dict-based, no early stop): all agree.
- All round-2 variants agree with round 1 on every suite case.

## Files in the repo

- `main.py` — the solver (5,388 bytes).
- `README.md`, `LICENSE` (MIT), `BUILD_LOG.md` (this file).
- `.makefun/owner.json` — wallet claim file.

Total repo size 8,616 bytes, far under the 1 MiB cap. No secrets,
personal names, phone numbers, e-mail addresses or street addresses
anywhere in the repo (grep-checked).

## Residual risks

- Timings are local (Python 3.12.3, noisy shared CPU); the grader
  runs Python 3.13 about 5–8x slower than a fast laptop. The
  practice test at ~75–87 ms in-process here should land well
  inside the 1.6 s dev cap and the 1.65 s hidden caps, but the
  absolute grader time was not measured.
- The many-sources hidden test (291 sources) relies on the touched
  reset branch; it was validated on a synthetic analogue
  (308 sources, 31 ms in-process).
- `FRESH_LIMIT = 1,000,000` was chosen from the measured crossover;
  all hidden tests fall far from the boundary, so the choice is not
  load-bearing.
