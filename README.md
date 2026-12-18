# 32 Road Networks: Fastest Python Shortest Paths

[![make.fun bounty](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/denbisa/road-networks-shortest-paths/rank.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/denbisa/road-networks-shortest-paths/reward.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

Entry for the [make.fun](https://make.fun) contest
[32 Road Networks: Fastest Python Shortest Paths](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5):
pure Python, standard library only, zero dependencies.

## Approach

`main.py` reads the test's maps from `/input/<id>.in` and writes one
line per map to `/output/<id>.out`: the count of nodes reachable
from the map's dispatch hubs and the sum of their shortest distances
from the nearest hub. With no input files it reads stdin and writes
stdout, matching the public sample.

Parsing is one C-speed pass, `list(map(int, data.split()))`. Each map
runs a multi-source Dijkstra from all its hubs at once, with roads
stored per start node as `(v, w)` tuples and heap entries packed
into one integer, `(d << 13) | u`. Answers accumulate as nodes
settle, and a map stops once every node has settled. The cyclic
garbage collector is disabled, since every structure built here is
acyclic and freed by reference counting.

Two adaptive paths are picked from a cheap sample of a map's roads
(they are listed in random order) and verified before use: Dial's
algorithm with a circular bucket array when every road length is at
most 16, which covers the zero-length and small-length maps without
a heap; and dictionary de-duplication keeping only the shortest road
per ordered pair when most sampled roads are parallels of others, so
dense maps relax far fewer roads.

## Try it

```sh
printf '1\n5 6 2\n0 3\n0 1 4\n1 2 2\n3 2 1\n2 4 5\n0 4 10\n3 1 10\n' | python3 main.py
# 5 11
```

Licensed MIT; see `LICENSE`.
