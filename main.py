"""Exact 0/1 knapsack solver.

Reads one batch file from /input/<id>.in and writes one answer per case
to /output/<id>.out.  Each case is solved exactly by whichever exact
method is cheapest for that case's shape:

  * every usable item fits          -> the total value
  * few usable items                -> meet in the middle
  * small capacity                  -> DP over capacities
  * small total value               -> DP over values (min weight kept)
  * anything else                   -> Pareto frontier of (weight, value)

Standard library only.  Deterministic: same input, same output.
"""

import os
import sys
from bisect import bisect_right


def compress_by_weight(items, cap):
    """Keep, per weight, only the most valuable items that could be taken.

    A feasible set holds at most cap // w items of weight w, and swapping
    in the highest-value ones of that weight never lowers its value.
    """
    groups = {}
    for w, v in items:
        groups.setdefault(w, []).append(v)
    kept = []
    for w, values in groups.items():
        values.sort(reverse=True)
        kept.extend((w, v) for v in values[: cap // w])
    kept.sort()
    return kept


def compress_by_value(items, total_value):
    """Keep, per value, only the lightest items that could be taken."""
    groups = {}
    for w, v in items:
        groups.setdefault(v, []).append(w)
    kept = []
    for v, weights in groups.items():
        weights.sort()
        kept.extend((w, v) for w in weights[: total_value // v])
    kept.sort(key=lambda item: item[1])
    return kept


def slice_ops(items, limit, key):
    """Estimated inner-loop steps of a slice DP over `limit`, with the
    reachable frontier growing as items are added in ascending key order."""
    ops = 0
    reach = 0
    for item in items:
        k = item[key]
        top = reach + k
        if top > limit:
            top = limit
        if top >= k:
            ops += top + 1 - k
        reach += k
    return ops


def solve_capacity(items, cap):
    """DP over capacities: dp[c] = best value with weight at most c.

    Only the reachable prefix of dp is touched: after some items, no
    weight above their total can be formed yet.
    """
    dp = [0] * (cap + 1)
    reach = 0
    for w, v in items:
        top = reach + w
        if top > cap:
            top = cap
        if top >= w:
            src = dp[: top + 1 - w]
            dp[w : top + 1] = [
                a if a >= b + v else b + v for a, b in zip(dp[w : top + 1], src)
            ]
        reach += w
    # dp[c] holds the best value of a subset weighing at most c that the
    # reachable-prefix updates have priced in; the answer is its maximum.
    return max(dp)


def solve_value(items, cap, total_value):
    """DP over values: dp[x] = least weight reaching value x."""
    big = cap + 1
    dp = [big] * (total_value + 1)
    dp[0] = 0
    reach = 0
    for w, v in items:
        top = reach + v
        if top > total_value:
            top = total_value
        if top >= v:
            src = dp[: top + 1 - v]
            dp[v : top + 1] = [
                a if a <= b + w else b + w for a, b in zip(dp[v : top + 1], src)
            ]
        reach += v
    x = total_value
    while dp[x] > cap:
        x -= 1
    return x


def subsets(items, cap):
    """All subset (weight, value) pairs with weight at most cap."""
    pairs = [(0, 0)]
    for w, v in items:
        pairs += [(pw + w, pv + v) for pw, pv in pairs if pw + w <= cap]
    return pairs


def solve_mitm(items, cap):
    """Meet in the middle over two halves."""
    mid = len(items) // 2
    right = subsets(items[mid:], cap)
    right.sort()
    keep_w = []
    keep_v = []
    best = -1
    for w, v in right:
        if v > best:
            keep_w.append(w)
            keep_v.append(v)
            best = v
    answer = 0
    for w, v in subsets(items[:mid], cap):
        i = bisect_right(keep_w, cap - w) - 1
        cand = v + keep_v[i]
        if cand > answer:
            answer = cand
    return answer


def solve_frontier(items, cap):
    """Pareto frontier: weights ascending, values strictly increasing."""
    fw = [0]
    fv = [0]
    for w, v in items:
        merged_w = []
        merged_v = []
        i = j = 0
        nf = len(fw)
        best = -1
        while i < nf or j < nf:
            if j >= nf or (i < nf and fw[i] <= fw[j] + w):
                cw, cv = fw[i], fv[i]
                i += 1
            else:
                cw, cv = fw[j] + w, fv[j] + v
                j += 1
            if cw > cap:
                continue
            if cv > best:
                merged_w.append(cw)
                merged_v.append(cv)
                best = cv
        fw, fv = merged_w, merged_v
    return fv[-1]


def solve_case(raw_items, cap):
    items = [(w, v) for w, v in raw_items if w <= cap and v > 0]
    if not items:
        return 0
    total_w = 0
    total_v = 0
    for w, v in items:
        total_w += w
        total_v += v
    if total_w <= cap:
        return total_v
    n = len(items)
    options = []
    cap_items = None
    if cap <= 6000000:
        cap_items = compress_by_weight(items, cap)
        options.append((slice_ops(cap_items, cap, 0), 0))
    val_items = None
    val_total = total_v
    if total_v <= 6000000:
        val_items = compress_by_value(items, total_v)
        val_total = sum(v for _, v in val_items)
        options.append((slice_ops(val_items, val_total, 1), 1))
    if n <= 34:
        options.append(((1 << (n // 2 + 1)) * 4, 2))
    if not options:
        return solve_frontier(items, cap)
    kind = min(options)[1]
    if kind == 0:
        return solve_capacity(cap_items, cap)
    if kind == 1:
        return solve_value(val_items, cap, val_total)
    return solve_mitm(items, cap)


def main():
    in_dir = sys.argv[1] if len(sys.argv) > 1 else "/input"
    out_dir = sys.argv[2] if len(sys.argv) > 2 else "/output"
    name = sorted(os.listdir(in_dir))[0]
    with open(os.path.join(in_dir, name), "rb") as f:
        nums = list(map(int, f.read().split()))
    pos = 0
    t = nums[pos]
    pos += 1
    answers = []
    for _ in range(t):
        n = nums[pos]
        cap = nums[pos + 1]
        pos += 2
        raw = []
        for _ in range(n):
            raw.append((nums[pos], nums[pos + 1]))
            pos += 2
        answers.append(solve_case(raw, cap))
    stem = name[:-3] if name.endswith(".in") else name
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, stem + ".out"), "w") as f:
        f.write("\n".join(map(str, answers)) + "\n")


if __name__ == "__main__":
    main()
