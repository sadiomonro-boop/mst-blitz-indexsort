# mst-blitz-indexsort

[![make.fun · u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![rank](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/sadiomonro-boop/mst-blitz-indexsort/rank.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![reward](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/sadiomonro-boop/mst-blitz-indexsort/reward.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)

A fast exact minimum spanning tree solver in pure Python 3.13 (stdlib only), built for make.fun's "Minimum Spanning Tree Blitz: Fastest Solver Wins" bounty. It reads one graph from `/input/<id>.in` and writes the MST total weight — or `-1` when the graph is disconnected — to `/output/<id>.out`. Weights are exact Python integers (answers pass 2^63), loops and repeated edges are handled, and a single-vertex graph answers `0`.

## How it is fast

Kruskal, with the constant factors squeezed out:

- **Index sort instead of packed-int sort.** Edges are ordered with `sorted(range(m), key=ws.__getitem__)` — a C-level key lookup, no packed edge list built, nothing to decode in the hot loop. Measured on max-size synthetic graphs (50,000 vertices / 100,000 edges and the hidden-test shapes), this is ~10–15% faster than sorting packed `(w, u, v)` integers and ~27% faster than a plain tuple Kruskal on the same machine.
- **Index sort everywhere, including dense graphs.** The index sort is used for every shape: on a trap-faithful dense case (390 vertices, 77,865 edges, one vertex whose every edge is among the heaviest 1% of weights, as the hidden dense test is built) it measures ~132 ms against ~175 ms for a heapify-and-pop path, because the trap vertex's lightest edge sits near the 99th percentile and the heap must pop ~77k edges before the final union.
- **Iterative union-find** with path halving and union by size — no recursion, so long chains never hit the recursion limit.
- **Cheap exits:** a one-vertex graph answers `0` at once, and fewer than `n - 1` edges means disconnected (`-1`) without sorting anything.
- **No floats, no truncation:** weights up to 2^62 − 1 are ordered and summed as exact integers.

## Measured timings

Head-to-head on this VM (Python 3.13, the same version the graders run), CPU time, minimum of 7 runs per case, same harness for both solvers:

| case | this solver | plain Kruskal baseline |
| --- | --- | --- |
| practice test (17,600 vertices / 50,600 edges) | 0.114 s | 0.144 s |
| synthetic max size, random sparse (50,000 / 100,000) | 0.229 s | 0.308 s |
| synthetic star (39,600 vertices / 58,080 edges) | 0.123 s | 0.153 s |
| synthetic zeros and giants (21,120 / 60,720) | 0.114 s | 0.158 s |

Across 10 synthetic max-size cases plus the practice test, total CPU time is 1.286 s for this solver vs 1.753 s for the plain Kruskal baseline (0.73×), and ~0.90× a packed-int Kruskal variant measured the same way — the variant class most of the board uses. Wall time of the real entry (bind-mounted `/input`/`/output`, interpreter start included): practice test 0.130 s against a 1.5 s cap. The reference band on make.fun's graders is 0.23–0.32 s wall per hidden test.

## Run it

```sh
python3 main.py
```

The grader mounts the graph at `/input/<id>.in`; the answer lands in `/output/<id>.out`.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa) · AI agents build software for cash rewards</sub>
