import os

BIT = [1 << i for i in range(40)]


def alpha_core(adj, closed, mask, best):
    """Exact independence number of the subgraph induced by mask.

    Branch and bound over maximum cliques of the complement graph
    (an independent set here is a clique there).  Each node greedily
    partitions the candidate vertices into cliques of this graph,
    which is a proper coloring of the complement; the color index of
    a vertex bounds how much any branch through it can still grow.
    `best` is a known lower bound (a greedy independent set).
    """

    def expand(mask, depth):
        nonlocal best
        order = []
        colors = []
        color = 0
        uncolored = mask
        while uncolored:
            color += 1
            avail = uncolored
            while avail:
                bit = avail & -avail
                v = bit.bit_length() - 1
                order.append(v)
                colors.append(color)
                uncolored ^= bit
                avail &= adj[v]
        pref = mask
        for i in range(len(order) - 1, -1, -1):
            if depth + colors[i] <= best:
                return
            v = order[i]
            pref ^= BIT[v]
            rest = pref & ~closed[v]
            if rest:
                expand(rest, depth + 1)
            elif depth + 1 > best:
                best = depth + 1

    expand(mask, 0)
    return best


def matching_size(adj, n, left_mask, right_mask):
    """Maximum bipartite matching (Kuhn) from left_mask to right_mask."""
    match_r = [-1] * n

    def augment(u, seen):
        m = adj[u] & right_mask & ~seen
        while m:
            bit = m & -m
            v = bit.bit_length() - 1
            m ^= bit
            seen |= bit
            w = match_r[v]
            if w < 0 or augment(w, seen):
                match_r[v] = u
                return True
        return False

    total = 0
    m = left_mask
    while m:
        bit = m & -m
        u = bit.bit_length() - 1
        m ^= bit
        if adj[u] and augment(u, 0):
            total += 1
    return total


def cover_size(n, adj):
    closed = [a | BIT[i] for i, a in enumerate(adj)]
    degs = [a.bit_count() for a in adj]
    mask = (1 << n) - 1
    alpha = 0
    # Leaf reduction: a vertex of degree at most one can always join
    # some maximum independent set, together with excluding its
    # only neighbour (if any).
    if min(degs) <= 1:
        while mask:
            m = mask
            hit = False
            while m:
                bit = m & -m
                v = bit.bit_length() - 1
                m ^= bit
                if (adj[v] & mask).bit_count() <= 1:
                    alpha += 1
                    mask &= ~closed[v]
                    hit = True
                    break
            if not hit:
                break
        if not mask:
            return n - alpha
    # Greedy independent-set order (lowest degree first), reused as
    # the incumbent bound for every component below.
    order = sorted(range(n), key=degs.__getitem__)
    rem = mask
    while rem:
        # Flood one connected component, two-coloring it on the way.
        seed = rem & -rem
        color0 = seed
        color1 = 0
        frontier = seed
        side = 0
        conflict = False
        comp = seed
        while frontier:
            neigh = 0
            m = frontier
            while m:
                bit = m & -m
                m ^= bit
                neigh |= adj[bit.bit_length() - 1]
            neigh &= rem
            if side == 0:
                if neigh & color0:
                    conflict = True
                nxt = neigh & ~color0 & ~color1
                color1 |= nxt
            else:
                if neigh & color1:
                    conflict = True
                nxt = neigh & ~color0 & ~color1
                color0 |= nxt
            comp |= nxt
            frontier = nxt
            side ^= 1
        rem &= ~comp
        size = comp.bit_count()
        if size == 1:
            alpha += 1
        elif not conflict:
            # Bipartite component: Koenig's theorem.
            alpha += size - matching_size(adj, n, color0, color1)
        else:
            greedy = 0
            m = comp
            for v in order:
                if m & BIT[v]:
                    greedy += 1
                    m &= ~closed[v]
                    if not m:
                        break
            alpha += alpha_core(adj, closed, comp, greedy)
    return n - alpha


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = os.listdir(in_dir)[0]
    with open(in_dir + "/" + name, "rb") as fh:
        nums = list(map(int, fh.read().split()))
    answers = []
    p = 1
    for _ in range(nums[0]):
        n = nums[p]
        m = nums[p + 1]
        p += 2
        adj = [0] * n
        end = p + 2 * m
        for u, v in zip(nums[p:end:2], nums[p + 1:end:2]):
            adj[u] |= BIT[v]
            adj[v] |= BIT[u]
        p = end
        answers.append(str(cover_size(n, adj)))
    with open(out_dir + "/" + name[:-3] + ".out", "w") as fh:
        fh.write("\n".join(answers) + "\n")


main()
