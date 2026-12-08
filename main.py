#!/usr/bin/env python3
# Source-only entry: no compiled artifacts are shipped in this repository.
"""Exact 0/1 knapsack solver (revised version).

Reads the only file in /input, writes answers to /output/<id>.out.
Per case it drops unusable items (weight > W or value 0), returns the
total value when everything fits, and otherwise picks the cheapest of
DP over capacities, DP over values, or meet in the middle; a Pareto
frontier DP covers any case where none of the three is bounded.
"""
import os
from bisect import bisect_right
from pathlib import Path


# Strategy 1: classic DP indexed by capacity; best when cap is small.
def dp_capacity(items, cap):
    dp = [0] * (cap + 1)
    for w, v in items:
        if w > cap:
            continue
        dp[w:] = [max(a, b + v) for a, b in zip(dp[w:], dp)]
    return dp[cap]


def dp_value(items, total_v, cap):
    inf = float("inf")
    dp = [inf] * (total_v + 1)
    dp[0] = 0
    for w, v in items:
        if v == 0:
            continue
        dp[v:] = [min(a, b + w) for a, b in zip(dp[v:], dp)]
    best = 0
    for val, wt in enumerate(dp):
        if wt <= cap and val > best:
            best = val
    return best


def pareto_pairs(pairs):
    pairs.sort()
    out_w = []
    out_v = []
    best = -1
    for w, v in pairs:
        if v > best:
            out_w.append(w)
            out_v.append(v)
            best = v
    return out_w, out_v


def meet_middle(items, cap):
    items = sorted(items)
    half = len(items) // 2
    left = [(0, 0)]
    for w, v in items[:half]:
        left += [(lw + w, lv + v) for lw, lv in left if lw + w <= cap]
    right = [(0, 0)]
    for w, v in items[half:]:
        right += [(rw + w, rv + v) for rw, rv in right if rw + w <= cap]
    rw_list, rv_list = pareto_pairs(right)
    ans = 0
    for w, v in left:
        i = bisect_right(rw_list, cap - w) - 1
        if i >= 0:
            cand = v + rv_list[i]
            if cand > ans:
                ans = cand
    return ans


def frontier_dp(items, cap):
    ws = [0]
    vs = [0]
    for w, v in items:
        cand = [(fw + w, fv + v) for fw, fv in zip(ws, vs) if fw + w <= cap]
        merged = []
        i = j = 0
        best = -1
        while i < len(ws) or j < len(cand):
            if j == len(cand) or (i < len(ws) and ws[i] <= cand[j][0]):
                pw, pv = ws[i], vs[i]
                i += 1
            else:
                pw, pv = cand[j]
                j += 1
            if pv > best:
                merged.append((pw, pv))
                best = pv
        ws = [p[0] for p in merged]
        vs = [p[1] for p in merged]
    return vs[-1]


# Dispatcher: estimate each strategy's cost, run the cheapest bounded one,
# and fall back to the Pareto frontier DP when none of them is bounded.
def solve_case(items, cap):
    usable = [(w, v) for w, v in items if w <= cap and v > 0]
    if not usable:
        return 0
    total_w = sum(w for w, _ in usable)
    if total_w <= cap:
        return sum(v for _, v in usable)
    total_v = sum(v for _, v in usable)
    n = len(usable)
    inf = float("inf")
    cost_cap = n * cap if cap <= 2_000_000 else inf
    cost_val = n * total_v if total_v <= 2_000_000 else inf
    cost_mitm = (1 << (n // 2 + 1)) * 24 if n <= 30 else inf
    best = min(cost_cap, cost_val, cost_mitm)
    if best == inf:
        return frontier_dp(usable, cap)
    if best == cost_mitm:
        return meet_middle(usable, cap)
    if best == cost_cap:
        return dp_capacity(usable, cap)
    return dp_value(usable, total_v, cap)


def main():
    in_dir = Path(os.environ.get("MAKEFUN_INPUT_DIR") or "/input")
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    in_files = sorted(in_dir.glob("*.in"))
    if not in_files:
        return
    src = in_files[0]
    data = list(map(int, src.read_bytes().split()))
    it = iter(data)
    t = next(it, 0)
    out_lines = []
    for _ in range(t):
        n = next(it)
        cap = next(it)
        items = [(next(it), next(it)) for _ in range(n)]
        out_lines.append(str(solve_case(items, cap)))
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / (src.stem + ".out")).write_text("\n".join(out_lines) + "\n")


if __name__ == "__main__":
    main()
