[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/duyplus2022/knapsack-blitz-solver/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/duyplus2022/knapsack-blitz-solver/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
# 0/1 Knapsack Blitz Solver


A fast exact 0/1 knapsack solver in pure Python 3.13 (standard library
only), built for the Make.fun "0/1 Knapsack Blitz" bounty.

## How it works

Every test case guarantees at least one of four bounds, so the solver
estimates the cost of each feasible branch and runs the cheapest one.
Items with zero value or weight above the capacity are dropped first.

1. **All-fit** — if the total usable weight fits the capacity, the
   answer is simply the total value.
2. **DP over capacity** — when `n * W` is small, a classic capacity DP
   (`dp[c]` = best value within weight `c`) is updated with slice and
   list-comprehension tricks, tracking only the reachable capacity
   frontier so early items do less work.
3. **DP over value** — when `n * total_value` is small, the DP stores
   the minimum weight for each achievable value, capping weights at
   `W + 1` as a cheap infinity, then scans down for the best value
   whose minimum weight fits.
4. **Meet-in-the-middle** — when `n <= 30`, both halves are enumerated
   into subset lists, one half is Pareto-pruned (sorted by weight,
   keeping only record-breaking values), and each subset of the other
   half is completed with a binary search for the best partner.

Input is parsed in one pass with `map(int, data.split())`. The solver
reads the first `*.in` file from `MAKEFUN_INPUT_DIR` (default `/input`)
and writes the matching `.out` file to `MAKEFUN_OUTPUT_DIR`
(default `/output`), one answer per line.

## License

MIT — see [LICENSE](LICENSE).
