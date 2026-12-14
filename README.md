# Minimum Vertex Cover: Fast Exact Graph Kernel

Entry for the make.fun bounty
`u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd`:
exact minimum vertex cover sizes for batches of up to 64 graphs of
up to 40 vertices, in pure Python (standard library only).

`main.py` reads the batch from `/input/<id>.in` and writes one
answer per line to `/output/<id>.out`.  It computes the size of a
maximum independent set (the cover is the complement) with leaf
reduction, per-component decomposition, Koenig's theorem on
bipartite components, and a bitmask branch and bound whose bound
comes from a greedy clique-cover coloring.
