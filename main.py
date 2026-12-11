#!/usr/bin/env python3
"""0/1 Knapsack Blitz solver.

Each test case guarantees at least one of four bounds (n = usable items):
  1. n * W <= 2,000,000          -> DP over capacity
  2. n * total_value <= 2,000,000 -> DP over value
  3. n <= 30                      -> meet-in-the-middle
  4. total weight <= W            -> take everything
The cheapest feasible branch is picked by a rough operation estimate.
"""

import os
import sys
from bisect import bisect_right
from glob import glob


def solve_capacity(items, capacity):
    """DP over capacity: dp[c] = best value with total weight <= c.

    dp only grows up to the reachable frontier (total weight of the
    items seen so far, capped at the capacity). Capacities beyond the
    old frontier inherit the best value so far, since extra room can
    never hurt; this keeps dp non-decreasing, which the recurrence
    relies on.
    """
    dp = [0]
    reached = 0  # largest capacity covered by dp so far
    # Lightest items first: the reachable frontier grows as slowly as
    # possible, so the slice updates stay short for longer.
    for weight, value in sorted(items):
        new_reached = reached + weight
        if new_reached > capacity:
            new_reached = capacity
        if new_reached > reached:
            dp.extend([dp[reached]] * (new_reached - reached))
            reached = new_reached
        segment = dp[weight:reached + 1]
        previous = dp[:reached + 1 - weight]
        dp[weight:reached + 1] = [
            current if current >= before + value else before + value
            for current, before in zip(segment, previous)
        ]
    return dp[reached]


def solve_value(items, capacity, total_value):
    """DP over value: dp[v] = minimum weight achieving value v.

    Weights above the capacity are capped at capacity + 1, which acts
    as infinity while keeping the arithmetic small.
    """
    infinity = capacity + 1
    dp = [infinity] * (total_value + 1)
    dp[0] = 0
    reached = 0  # largest value reachable so far
    # Smallest values first, same frontier argument as the capacity DP.
    for weight, value in sorted(items, key=lambda pair: pair[1]):
        reached += value
        segment = dp[value:reached + 1]
        previous = dp[:reached + 1 - value]
        dp[value:reached + 1] = [
            current if current <= before + weight else before + weight
            for current, before in zip(segment, previous)
        ]
    for value in range(total_value, -1, -1):
        if dp[value] <= capacity:
            return value
    return 0


def enumerate_subsets(items, capacity):
    """All (weight, value) subsets whose weight fits the capacity."""
    subsets = [(0, 0)]
    for weight, value in items:
        subsets += [
            (sub_weight + weight, sub_value + value)
            for sub_weight, sub_value in subsets
            if sub_weight + weight <= capacity
        ]
    return subsets


def solve_meet_in_the_middle(items, capacity):
    """Split in half, Pareto-prune one half, binary-search the other."""
    half = len(items) // 2
    left = enumerate_subsets(items[:half], capacity)
    right = enumerate_subsets(items[half:], capacity)

    # Keep only non-dominated right subsets: sorted by weight, a subset
    # survives only if its value beats every lighter subset.
    right.sort(key=lambda pair: (pair[0], -pair[1]))
    pruned_weights = []
    pruned_values = []
    best_value = -1
    for weight, value in right:
        if value > best_value:
            pruned_weights.append(weight)
            pruned_values.append(value)
            best_value = value

    answer = 0
    for weight, value in left:
        index = bisect_right(pruned_weights, capacity - weight) - 1
        if index >= 0:
            candidate = value + pruned_values[index]
            if candidate > answer:
                answer = candidate
    return answer


def solve_case(items, capacity):
    """Pick the cheapest feasible branch for one test case."""
    usable = [
        (weight, value)
        for weight, value in items
        if value > 0 and weight <= capacity
    ]
    if not usable:
        return 0

    total_weight = sum(weight for weight, _ in usable)
    total_value = sum(value for _, value in usable)
    if total_weight <= capacity:
        return total_value

    count = len(usable)
    options = []
    if capacity <= 5_000_000:
        options.append((count * capacity // 2, 0))
    if total_value <= 5_000_000:
        options.append((count * total_value // 2, 1))
    if count <= 34:
        options.append(((1 << ((count + 1) // 2)) * 4, 2))

    if not options:
        # Outside the stated bounds; stay correct with the least-bad
        # branch rather than failing outright.
        if count <= 40:
            return solve_meet_in_the_middle(usable, capacity)
        if capacity < total_value:
            return solve_capacity(usable, capacity)
        return solve_value(usable, capacity, total_value)

    branch = min(options)[1]
    if branch == 0:
        return solve_capacity(usable, capacity)
    if branch == 1:
        return solve_value(usable, capacity, total_value)
    return solve_meet_in_the_middle(usable, capacity)


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")

    input_files = sorted(glob(os.path.join(input_dir, "*.in")))
    if not input_files:
        return
    input_path = input_files[0]

    with open(input_path, "rb") as handle:
        numbers = list(map(int, handle.read().split()))

    answers = []
    if numbers:
        position = 0
        test_count = numbers[position]
        position += 1
        for _ in range(test_count):
            if position + 1 >= len(numbers):
                break
            item_count = numbers[position]
            capacity = numbers[position + 1]
            position += 2
            items = []
            for _ in range(item_count):
                weight = numbers[position]
                value = numbers[position + 1]
                position += 2
                items.append((weight, value))
            answers.append(str(solve_case(items, capacity)))

    os.makedirs(output_dir, exist_ok=True)
    output_name = os.path.splitext(os.path.basename(input_path))[0] + ".out"
    output_path = os.path.join(output_dir, output_name)
    with open(output_path, "w", encoding="utf-8") as handle:
        if answers:
            handle.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    sys.setrecursionlimit(1000000)
    main()
