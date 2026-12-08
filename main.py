import os
from bisect import bisect_right

# 0/1 Knapsack Blitz -- variant C: hybrid dispatcher + branch-and-bound.
# File I/O only: read /input/<id>.in, write /output/<id>.out.
# NOTE on pruning: an item is NEVER dropped because another item has
# <= weight and >= value. That "dominance" is unsound for 0/1 knapsack:
# e.g. A=(1,5), B=(1,4), W=2 -> optimum takes BOTH (9); dropping B
# gives 5. Only weight>W and value==0 items are filtered (both provably
# useless: value-0 items never raise the total, overweight items never fit).


def dp_capacity(items, W):
    # 1-D DP over capacities, list-comprehension inner step.
    dp = [0] * (W + 1)
    for w, v in items:
        # dp[x] = max(dp[x], dp[x-w] + v) for x >= w.
        # Slices are copies, so the RHS reads the pre-item row.
        lim = W + 1 - w
        dp[w:] = [a if a >= (c := b + v) else c
                  for a, b in zip(dp[w:], dp[:lim])]
    return dp[W]


def dp_value(items, V, W):
    # Min weight to reach each value; answer is the largest value whose
    # min weight fits. INF is any weight > W.
    INF = W + 1
    dw = [INF] * (V + 1)
    dw[0] = 0
    for w, v in items:
        lim = V + 1 - v
        dw[v:] = [a if a <= (c := b + w) else c
                  for a, b in zip(dw[v:], dw[:lim])]
    ans = 0
    for val in range(V, -1, -1):
        if dw[val] <= W:
            ans = val
            break
    return ans


def pareto(items, W, cap=50000):
    # Pareto frontier of (weight, value) pairs, built item by item.
    # Returns None if the frontier grows past cap (caller falls back).
    # Very fast when few pairs survive (e.g. huge weights, n <= 30).
    frontier = [(0, 0)]
    for w, v in items:
        if w > W or v <= 0:
            continue
        cand = [(sw + w, sv + v) for sw, sv in frontier if sw + w <= W]
        merged = sorted(frontier + cand)
        nf = []
        best = -1
        for sw, sv in merged:
            if sv > best:
                best = sv
                nf.append((sw, sv))
        frontier = nf
        if len(frontier) > cap:
            return None
    return max(sv for _, sv in frontier)


def mitm(items, W):
    # Meet in the middle, n <= 30. Exact-fill safe: bisect_right on
    # weights <= remaining, so a pair filling W exactly is found.
    n = len(items)
    h = n // 2
    left = items[:h]
    right = items[h:]

    def enum(part):
        subs = [(0, 0)]
        for w, v in part:
            subs += [(sw + w, sv + v) for sw, sv in subs
                     if sw + w <= W]
        subs.sort()
        # keep only Pareto-optimal (weight asc, value strictly increasing)
        pruned = []
        best = -1
        for sw, sv in subs:
            if sv > best:
                best = sv
                pruned.append((sw, sv))
        return pruned

    L = enum(left)
    R = enum(right)
    rw = [p[0] for p in R]
    rv = [p[1] for p in R]
    ans = 0
    for sw, sv in L:
        i = bisect_right(rw, W - sw) - 1
        if i >= 0:
            tot = sv + rv[i]
            if tot > ans:
                ans = tot
    return ans


def branch_and_bound(items, W):
    # Exact branch-and-bound. Items sorted by value density; fractional
    # knapsack bound via prefix sums + bisect (O(log n) per node).
    # Depth-first, include-first, greedy incumbent.
    order = sorted(items, key=lambda t: (-(t[1] / t[0]), t[0]))
    n = len(order)
    ws = [t[0] for t in order]
    vs = [t[1] for t in order]
    # prefix sums of weight/value from each index onward are handled by
    # cumulative arrays; bound(i, rem) fills greedily from item i.
    pw = [0] * (n + 1)
    pv = [0] * (n + 1)
    for i in range(n):
        pw[i + 1] = pw[i] + ws[i]
        pv[i + 1] = pv[i] + vs[i]

    # greedy incumbent (0/1, density order)
    rem = W
    best = 0
    for i in range(n):
        if ws[i] <= rem:
            rem -= ws[i]
            best += vs[i]

    # iterative DFS: stack of (index, weight_used, value)
    stack = [(0, 0, 0)]
    nodes = 0
    while stack:
        i, used, val = stack.pop()
        nodes += 1
        if nodes > 400000:
            return None  # give up; caller falls back to DP
        if i >= n:
            if val > best:
                best = val
            continue
        rem = W - used
        if rem <= 0:
            if val > best:
                best = val
            continue
        # fractional upper bound from item i with capacity rem
        # find furthest j with pw[j]-pw[i] <= rem
        base_w = pw[i]
        j = bisect_right(pw, base_w + rem, i, n + 1) - 1
        bound = val + (pv[j] - pv[i])
        if j < n:
            left = rem - (pw[j] - base_w)
            if left > 0:
                bound += left * vs[j] / ws[j]
        if bound <= best:
            continue
        # push exclude first so include is explored first
        stack.append((i + 1, used, val))
        if ws[i] <= rem:
            stack.append((i + 1, used + ws[i], val + vs[i]))
    return best


def solve_case(items, W, tot_v):
    n = len(items)
    if n == 0 or W == 0:
        return 0
    cost_cap = n * W
    cost_val = n * tot_v
    # Small n, both DPs expensive: Pareto frontier first (usually tiny
    # for huge-weight cases), exact MITM as the bounded fallback.
    if n <= 30 and cost_cap > 120000 and cost_val > 120000:
        r = pareto(items, W)
        if r is not None:
            return r
        return mitm(items, W)
    # Branch-and-bound when both DPs are expensive, n is moderate, and
    # the capacity holds many items on average (W >= 8 * mean weight):
    # then the fractional bound is nearly exact and B&B crushes DP
    # (measured 8-500x faster at ~2M DP cells). When the capacity holds
    # only a few items the bound is loose, so DP wins instead (f07:
    # W/mean-weight ~ 4 -> DP-cap, 73ms vs B&B 123ms).
    cheap = cost_cap if cost_cap < cost_val else cost_val
    if 30 < n <= 200 and cheap >= 600000:
        sum_w = 0
        for w, _ in items:
            sum_w += w
        if W * n >= 8 * sum_w:  # W >= 8 * mean weight
            r = branch_and_bound(items, W)
            if r is not None:
                return r
    # Cheapest DP whose array fits; both are bounded by the guarantee
    # (n*W <= 2M or n*V <= 2M), the 4M guard is only a safety net.
    if cost_cap <= cost_val:
        if cost_cap <= 4000000:
            return dp_capacity(items, W)
    elif cost_val <= 4000000:
        return dp_value(items, tot_v, W)
    # Safety net for an input outside the stated bounds (never happens
    # per the rules): B&B, then capped Pareto, then Pareto uncapped.
    if n <= 200:
        r = branch_and_bound(items, W)
        if r is not None:
            return r
    r = pareto(items, W, cap=200000)
    if r is not None:
        return r
    return pareto(items, W, cap=1 << 62)


def main():
    names = os.listdir('/input')
    name = names[0]
    with open('/input/' + name, 'rb') as f:
        data = f.read()
    nums = list(map(int, data.split()))
    p = 0
    T = nums[0]
    p = 1
    out = []
    for _ in range(T):
        N = nums[p]
        W = nums[p + 1]
        p += 2
        items = []
        tot_w = 0
        tot_v = 0
        for _ in range(N):
            w = nums[p]
            v = nums[p + 1]
            p += 2
            if w <= W and v > 0:
                items.append((w, v))
                tot_w += w
                tot_v += v
        if not items or W == 0:
            out.append('0')
        elif tot_w <= W:
            out.append(str(tot_v))
        else:
            out.append(str(solve_case(items, W, tot_v)))
    os.makedirs('/output', exist_ok=True)
    stem = name[:-3] if name.endswith('.in') else name
    with open('/output/' + stem + '.out', 'w') as f:
        f.write('\n'.join(out))
        f.write('\n')


if __name__ == '__main__':
    main()
