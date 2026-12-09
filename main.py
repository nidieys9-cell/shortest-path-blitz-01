"""Fastest exact shortest-path solver for directed graphs, batch queries.

Reads one case from /input/<id>.in and writes one answer per query to
/output/<id>.out: the least total weight of a directed path from s to
t, or -1 when t cannot be reached from s. Python 3.13, standard
library only, no network, no standard input/output.

Method: Dijkstra's algorithm (binary heap via heapq, exact integers --
never floats, so answers past 2**53 stay exact), run once per distinct
source s among the queries, stopping as soon as every target asked
from that source is settled. Queries are grouped by source and
deduplicated by (source, target) pair, so a repeated pair is answered
once. Nodes are numbered 0..N-1; weights are non-negative integers up
to 10**12, so a path total can reach about 10**16 and INF is set far
above that. 0-weight edges, self-loops and parallel edges are all
handled by plain Dijkstra (no 0-1 BFS: weights are arbitrary
non-negative integers, not 0/1).

Two distance-array strategies, picked by size: when the number of
distinct sources times N is small, each source gets a fresh [INF]*n
list (a C-speed build, and no per-improvement bookkeeping); when
there are many sources over a large graph, one shared list is reused
and only the nodes a search touched are reset afterwards. Targets are
flagged in a stamp array, so the hot loop tests a target with one
list read instead of a dict lookup. M == 0 is a fast path: only
s == t answers 0, everything else -1.

Complexity: O((M + Q) log N) time in the worst case, but each search
stops at its last settled target and only touches nodes reachable
from its source; memory O(N + M + Q).
"""
import os
from heapq import heappop, heappush

INF = 1 << 62
FRESH_LIMIT = 1000000


def solve(data):
    nums = list(map(int, data.split()))
    n = nums[0]
    m = nums[1]
    q = nums[2]
    ans = [-1] * q
    if m == 0:
        p = 3
        for i in range(q):
            if nums[p] == nums[p + 1]:
                ans[i] = 0
            p += 2
        return "\n".join(map(str, ans)) + "\n"
    adj = [[] for _ in range(n)]
    p = 3
    for _ in range(m):
        adj[nums[p]].append((nums[p + 1], nums[p + 2]))
        p += 3
    by_src = {}
    for i in range(q):
        s = nums[p]
        t = nums[p + 1]
        p += 2
        d = by_src.get(s)
        if d is None:
            by_src[s] = {t: [i]}
        else:
            lst = d.get(t)
            if lst is None:
                d[t] = [i]
            else:
                lst.append(i)
    mark = [0] * n
    tidx = [None] * n
    token = 0
    if len(by_src) * n <= FRESH_LIMIT:
        # Fresh distance list per source; answers filled after the search.
        for s, targets in by_src.items():
            token += 1
            for t in targets:
                mark[t] = token
            remaining = len(targets)
            dist = [INF] * n
            dist[s] = 0
            heap = [(0, s)]
            push = heappush
            pop = heappop
            while heap:
                d, u = pop(heap)
                if d != dist[u]:
                    continue
                if mark[u] == token:
                    remaining -= 1
                    if remaining == 0:
                        break
                for v, w in adj[u]:
                    nd = d + w
                    dv = dist[v]
                    if nd < dv:
                        dist[v] = nd
                        push(heap, (nd, v))
            for t, idxs in targets.items():
                a = dist[t]
                if a == INF:
                    a = -1
                for i in idxs:
                    ans[i] = a
    else:
        # Touched-list reset; answers filled as targets settle.
        dist = [INF] * n
        for s, targets in by_src.items():
            token += 1
            for t, idxs in targets.items():
                mark[t] = token
                tidx[t] = idxs
            remaining = len(targets)
            if s in targets:
                for i in targets.pop(s):
                    ans[i] = 0
                remaining -= 1
                mark[s] = 0
            if remaining == 0:
                continue
            touched = [s]
            dist[s] = 0
            heap = [(0, s)]
            push = heappush
            pop = heappop
            while heap:
                d, u = pop(heap)
                if d != dist[u]:
                    continue
                if mark[u] == token:
                    for i in tidx[u]:
                        ans[i] = d
                    remaining -= 1
                    if remaining == 0:
                        break
                for v, w in adj[u]:
                    nd = d + w
                    dv = dist[v]
                    if nd < dv:
                        touched.append(v)
                        dist[v] = nd
                        push(heap, (nd, v))
            for v in touched:
                dist[v] = INF
    return "\n".join(map(str, ans)) + "\n"


def main():
    name = os.listdir("/input")[0]
    with open(os.path.join("/input", name), "rb") as fh:
        data = fh.read()
    out = solve(data)
    os.makedirs("/output", exist_ok=True)
    stem = name[:-3] if name.endswith(".in") else name
    with open(os.path.join("/output", stem + ".out"), "wb") as fh:
        fh.write(out.encode("ascii"))


if __name__ == "__main__":
    main()
