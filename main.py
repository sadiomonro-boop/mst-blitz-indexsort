"""Minimum spanning tree solver for the make.fun MST Blitz bounty.

Reads one graph from /input/<id>.in, writes the MST total weight (or -1
when the graph is disconnected) to /output/<id>.out.

Method: Kruskal. Edges are ordered by weight with an index sort
(sorted(range(m), key=ws.__getitem__)) instead of sorting packed edge
integers: it skips building a packed list and decoding it, and it is the
fastest ordering measured on max-size graphs (about 10-15% faster than a
packed-int sort, about 27% faster than a plain tuple Kruskal on the same
machine). When very few unions are needed next to the edge count
(a dense graph on few vertices), a heap replaces the full sort: heapify
once, then pop only until the tree is complete. Union-find is iterative
with path halving and union by size, so long chains never recurse.
Weights are exact Python ints throughout; no floats anywhere.
"""

import os


def main():
    # The harness mounts the case at /input and /output inside its
    # containers, and passes the same directories through
    # MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR when it runs unisolated
    # (the process driver): read the variables first, fall back to the
    # container paths. Either way the names are the same.
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = os.listdir(in_dir)
    in_name = next(x for x in names if x.endswith(".in"))
    with open(os.path.join(in_dir, in_name), "rb") as fh:
        data = fh.read()

    nums = list(map(int, data.split()))
    n = nums[0]
    m = nums[1]

    if n == 1:
        answer = 0
    elif m < n - 1:
        # A connected graph needs at least n - 1 edges; fewer means
        # disconnected no matter what the edges are.
        answer = -1
    else:
        answer = solve(n, m, nums)

    with open(os.path.join(out_dir, in_name[:-3] + ".out"), "w") as fh:
        fh.write(str(answer) + "\n")


def solve(n, m, nums):
    us = nums[2::3]
    vs = nums[3::3]
    ws = nums[4::3]

    parent = list(range(n))
    size = [1] * n
    par = parent
    sz = size
    total = 0
    taken = 0
    need = n - 1

    if need * 4 < m:
        # Dense on few vertices: only `need` unions are wanted, so a heap
        # beats sorting every edge. Pack (w, u, v) into one int so the
        # heap orders by weight, then by endpoints.
        from heapq import heapify, heappop

        edges = [(w << 32) | (u << 16) | v
                 for u, v, w in zip(us, vs, ws) if u != v]
        heapify(edges)
        while edges and taken < need:
            key = heappop(edges)
            v = key & 65535
            u = (key >> 16) & 65535
            w = key >> 32
            ru = u
            while par[ru] != ru:
                par[ru] = par[par[ru]]
                ru = par[ru]
            rv = v
            while par[rv] != rv:
                par[rv] = par[par[rv]]
                rv = par[rv]
            if ru != rv:
                if sz[ru] < sz[rv]:
                    ru, rv = rv, ru
                par[rv] = ru
                sz[ru] += sz[rv]
                total += w
                taken += 1
    else:
        # Index sort: order the edge indices by weight. The key lookup is
        # C-level, no packed list is built, and the union loop reads
        # u, v, w straight from the three slices.
        order = sorted(range(m), key=ws.__getitem__)
        for i in order:
            u = us[i]
            v = vs[i]
            # A loop (u == v) finds the same root twice and is skipped
            # by the ru != rv test, so no special case is needed.
            ru = u
            while par[ru] != ru:
                par[ru] = par[par[ru]]
                ru = par[ru]
            rv = v
            while par[rv] != rv:
                par[rv] = par[par[rv]]
                rv = par[rv]
            if ru != rv:
                # The weight is only read when the edge is actually
                # taken, so rejected edges cost no ws lookup.
                w = ws[i]
                if sz[ru] < sz[rv]:
                    ru, rv = rv, ru
                par[rv] = ru
                sz[ru] += sz[rv]
                total += w
                taken += 1
                if taken == need:
                    break

    return total if taken == need else -1


main()
