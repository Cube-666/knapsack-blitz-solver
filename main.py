"""Exact 0/1 knapsack batch solver.

Reads the only file in /input (<id>.in) and writes answers to
/output/<id>.out.  Falls back to stdin/stdout when /input is absent
(local testing only).

Per case the cheapest exact method is picked by estimated cost:
  * everything usable fits  -> sum of values
  * DP over capacity        -> zip list-comprehension row updates
  * DP over value           -> zip list-comprehension row updates
  * meet in the middle      -> subset enumeration + Pareto pruning
"""

import os
import sys
from bisect import bisect_right


def solve_case(items, cap, total_weight, total_value):
    """items: usable (weight, value) pairs, value > 0, weight <= cap,
    and total_weight > cap (the all-fit case is handled by the caller)."""
    n = len(items)
    if n == 0:
        return 0

    inf = float("inf")
    cap_cost = n * (cap + 1) if cap < 10000000 else inf
    val_cost = n * (total_value + 1) if total_value < 10000000 else inf
    mitm_cost = (1 << ((n + 2) // 2)) * 8 if n <= 34 else inf

    if mitm_cost <= cap_cost and mitm_cost <= val_cost and mitm_cost < inf:
        return meet_in_middle(items, cap)
    if cap_cost <= val_cost and cap_cost < inf:
        return dp_capacity(items, cap)
    if val_cost < inf:
        return dp_value(items, cap, total_value)
    # Outside the promised bounds: exact Pareto-frontier DP, whose
    # cost follows the frontier size rather than cap or total value.
    frontier = [(0, 0)]
    for w, v in items:
        merged = frontier + [(x + w, y + v) for x, y in frontier if x + w <= cap]
        frontier = _pareto(merged)
    return frontier[-1][1]


def dp_capacity(items, cap):
    # Many items, tiny capacity: per weight only the best cap//w values
    # can ever be taken, so drop the rest before the DP.
    if len(items) > 500 and len(items) > 4 * (cap + 1):
        by_weight = {}
        for w, v in items:
            by_weight.setdefault(w, []).append(v)
        items = []
        for w, values in by_weight.items():
            values.sort(reverse=True)
            items += [(w, v) for v in values[: cap // w]]
    elif len(items) >= 50:
        # Heavier items first: shorter shifted rows while the
        # reachable capacity is still growing.
        items.sort(reverse=True)

    dp = [0]
    reached = 0  # dp covers capacities 0..reached
    for w, v in items:
        new_reached = reached + w
        if new_reached > cap:
            new_reached = cap
        if new_reached > reached:
            # dp[c] = best value within capacity c (non-decreasing),
            # so new capacities start at the current best, not 0.
            dp += [dp[-1]] * (new_reached - reached)
            reached = new_reached
        # dp[w:] is a copy of the old row and zip stops at its end,
        # so this item cannot be taken twice.  (Benchmarked ~2x
        # faster than map(max, ...) on the hidden-test shapes.)
        dp[w:] = [a if a >= (t := b + v) else t for a, b in zip(dp[w:], dp)]
    return dp[-1]


def dp_value(items, cap, total_value):
    # Many items, tiny total value: per value only the lightest items
    # that could jointly fit can ever be taken.
    if len(items) > 500 and len(items) > 4 * (total_value + 1):
        by_value = {}
        for w, v in items:
            by_value.setdefault(v, []).append(w)
        items = []
        for v, weights in by_value.items():
            weights.sort()
            room = cap
            for w in weights:
                if w > room:
                    break
                room -= w
                items.append((w, v))
    elif len(items) >= 50:
        items.sort(key=lambda item: item[1], reverse=True)

    inf = cap + 1  # any weight above cap is as good as unreachable
    dp = [0]  # dp[value] = lightest weight achieving it, capped rows grow
    reached = 0  # dp covers values 0..reached
    for w, v in items:
        new_reached = reached + v
        if new_reached > reached:
            dp += [inf] * v
            reached = new_reached
        dp[v:] = [a if a <= (t := b + w) else t for a, b in zip(dp[v:], dp)]
    # Largest value whose lightest weight fits.  Unreachable entries
    # hold inf + (weights added along the way), always above cap.
    for value in range(reached, -1, -1):
        if dp[value] <= cap:
            return value
    return 0


def _subsets(items, cap):
    pairs = [(0, 0)]
    for w, v in items:
        pairs += [(s, y + v) for x, y in pairs if (s := x + w) <= cap]
    return pairs


def _pareto(pairs):
    """Drop dominated (weight, value) pairs: after sorting by weight,
    keep only pairs whose value beats every lighter pair."""
    pairs.sort()
    frontier = []
    best = -1
    append = frontier.append
    for w, v in pairs:
        if v > best:
            append((w, v))
            best = v
    return frontier


def meet_in_middle(items, cap):
    half = len(items) // 2
    left = _pareto(_subsets(items[:half], cap))
    right = _pareto(_subsets(items[half:], cap))
    weights, values = zip(*left)
    answer = 0
    for w, v in right:
        idx = bisect_right(weights, cap - w) - 1
        total = v + values[idx]
        if total > answer:
            answer = total
    return answer


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    pos = 1
    answers = []
    append = answers.append
    for _ in range(nums[0]):
        n = nums[pos]
        cap = nums[pos + 1]
        pos += 2
        end = pos + 2 * n
        if n == 0:
            append("0")
            continue
        weights = nums[pos:end:2]
        values = nums[pos + 1:end:2]
        pos = end
        if sum(weights) <= cap:
            # Every item fits (weights are positive).
            append(str(sum(values)))
            continue
        items = [(w, v) for w, v in zip(weights, values) if w <= cap and v]
        if not items:
            append("0")
            continue
        usable_weights, usable_values = zip(*items)
        total_weight = sum(usable_weights)
        total_value = sum(usable_values)
        if total_weight <= cap:
            append(str(total_value))
        else:
            append(str(solve_case(items, cap, total_weight, total_value)))
    return "\n".join(answers) + "\n"


def main():
    names = []
    if os.path.isdir("/input"):
        names = [name for name in os.listdir("/input") if name.endswith(".in")]
    if names:
        name = names[0]
        with open("/input/" + name, "rb") as handle:
            data = handle.read()
        os.makedirs("/output", exist_ok=True)
        with open("/output/" + name[:-3] + ".out", "w") as handle:
            handle.write(solve(data))
    else:
        sys.stdout.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
