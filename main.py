"""Exact set cover: branch and bound with bitmasks."""
import sys
sys.setrecursionlimit(10000)


def solve_one(U, masks):
    full = (1 << U) - 1
    masks = [m for m in set(masks) if m]
    # drop dominated masks
    masks.sort(key=lambda m: -bin(m).count("1"))
    keep = []
    for m in masks:
        if not any(m | k == k for k in keep):
            keep.append(m)
    masks = keep
    union = 0
    for m in masks:
        union |= m
    if union != full:
        return -1
    # greedy upper bound first, then prove optimality
    covered, greedy = 0, 0
    while covered != full:
        best = max(masks, key=lambda m: bin(m & ~covered).count("1"))
        covered |= best
        greedy += 1
    best_ans = [greedy]
    # element -> masks covering it
    by_elem = [[] for _ in range(U)]
    for m in masks:
        mm = m
        while mm:
            b = mm & -mm
            by_elem[b.bit_length() - 1].append(m)
            mm ^= b
    max_size = max(bin(m).count("1") for m in masks)

    def dfs(covered, chosen):
        if covered == full:
            if chosen < best_ans[0]:
                best_ans[0] = chosen
            return
        remaining = bin(full & ~covered).count("1")
        lower = -(-remaining // max_size)
        if chosen + lower >= best_ans[0]:
            return
        # pick uncovered element with fewest covering masks
        unc = full & ~covered
        pick, pick_opts = None, None
        mm = unc
        while mm:
            b = mm & -mm
            e = b.bit_length() - 1
            opts = by_elem[e]
            if pick_opts is None or len(opts) < len(pick_opts):
                pick, pick_opts = e, opts
                if len(opts) <= 1:
                    break
            mm ^= b
        for m in sorted(pick_opts, key=lambda m: -bin(m & unc).count("1")):
            dfs(covered | m, chosen + 1)

    dfs(0, 0)
    return best_ans[0]


def main():
    data = list(map(int, sys.stdin.read().split()))
    if not data:
        return
    it = iter(data)
    t = next(it)
    out = []
    for _ in range(t):
        U = next(it); M = next(it)
        masks = []
        for _ in range(M):
            k = next(it)
            mask = 0
            for _ in range(k):
                mask |= 1 << next(it)
            masks.append(mask)
        out.append(str(solve_one(U, masks)))
    sys.stdout.write("\n".join(out))


if __name__ == "__main__":
    main()
