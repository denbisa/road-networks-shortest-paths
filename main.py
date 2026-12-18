import os
import sys
from gc import disable as _gc_disable
from heapq import heappop, heappush

# Multi-source Dijkstra over every map in one test.
#
# Parsing is one C-speed pass: list(map(int, data.split())).  Roads are
# stored per start node as (v, w) tuples, and heap entries are
# packed into one int, (d << 13) | u (u < 5000 < 8192).  The cyclic
# garbage collector is disabled: every structure here is acyclic and
# freed by reference counting, so its scans are pure overhead.
#
# Two adaptive paths, both decided by a cheap sample of the map's
# roads (roads are listed in random order) and verified before use:
# - Dial's algorithm with a circular bucket array when every road
#   length is <= 16 (zero-length and small-length maps): no heap.
# - Dictionary de-duplication keeping the shortest road per ordered
#   pair when a sample shows most roads are parallels of others
#   (dense maps), so Dijkstra relaxes far fewer roads.
# Answers accumulate as nodes settle, and a map stops as soon as
# every node has settled.


def solve(data):
    _gc_disable()
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    out = []
    append = out.append
    p = 1
    for _ in range(nums[0]):
        n = nums[p]
        m = nums[p + 1]
        s = nums[p + 2]
        p += 3
        hubs = nums[p:p + s]
        p += s
        if m == 0:
            append(f"{s} 0")
            continue
        if s == n:
            append(f"{n} 0")
            p += 3 * m
            continue
        us = nums[p:p + 3 * m:3]
        vs = nums[p + 1:p + 3 * m:3]
        ws = nums[p + 2:p + 3 * m:3]
        p += 3 * m

        # Sample the first roads to pick a path for this map.
        sample = m if m < 512 else 512
        wmax = max(ws[:sample])
        small = wmax <= 16
        if small and sample < m:
            wmax = max(ws)
            small = wmax <= 16
        dedupe = False
        if m > 8 * n:
            dsample = m if m < 3000 else 3000
            pairs = len(set(zip(us[:dsample], vs[:dsample])))
            dedupe = pairs * 10 < dsample * 7

        if dedupe:
            adj = [{} for _ in range(n)]
            for u, v, w in zip(us, vs, ws):
                if u != v:
                    du = adj[u]
                    old = du.get(v)
                    if old is None or w < old:
                        du[v] = w
            adj = [list(du.items()) for du in adj]
        else:
            adj = [[] for _ in range(n)]
            for u, v, w in zip(us, vs, ws):
                adj[u].append((v, w))
        del us, vs, ws

        dist = [1 << 62] * n
        cnt = 0
        tot = 0
        if small:
            width = wmax + 1
            buckets = [[] for _ in range(width)]
            for h in hubs:
                if dist[h]:
                    dist[h] = 0
                    buckets[0].append(h)
            queued = len(buckets[0])
            d = 0
            idx = 0
            while queued and cnt < n:
                bucket = buckets[idx]
                if not bucket:
                    d += 1
                    idx += 1
                    if idx == width:
                        idx = 0
                    continue
                while bucket:
                    u = bucket.pop()
                    queued -= 1
                    if dist[u] != d:
                        continue
                    cnt += 1
                    tot += d
                    if cnt == n:
                        break
                    for v, w in adj[u]:
                        nd = d + w
                        if nd < dist[v]:
                            dist[v] = nd
                            j = idx + w
                            if j >= width:
                                j -= width
                            buckets[j].append(v)
                            queued += 1
                d += 1
                idx += 1
                if idx == width:
                    idx = 0
        else:
            heap = []
            for h in hubs:
                if dist[h]:
                    dist[h] = 0
                    heap.append(h)
            while heap:
                x = heappop(heap)
                d = x >> 13
                u = x & 8191
                if d != dist[u]:
                    continue
                cnt += 1
                tot += d
                if cnt == n:
                    break
                for v, w in adj[u]:
                    nd = d + w
                    if nd < dist[v]:
                        dist[v] = nd
                        heappush(heap, (nd << 13) | v)
        append(f"{cnt} {tot}")
    return "\n".join(out) + "\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        names = sorted(f for f in os.listdir(in_dir) if f.endswith(".in"))
    except OSError:
        names = []
    if not names:
        sys.stdout.write(solve(sys.stdin.buffer.read()))
        return
    os.makedirs(out_dir, exist_ok=True)
    for name in names:
        with open(os.path.join(in_dir, name), "rb") as fh:
            result = solve(fh.read())
        with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as fh:
            fh.write(result)


if __name__ == "__main__":
    main()
