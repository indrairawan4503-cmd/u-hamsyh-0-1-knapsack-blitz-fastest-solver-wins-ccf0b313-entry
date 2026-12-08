[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/indrairawan4503-cmd/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313-entry/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/indrairawan4503-cmd/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313-entry/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

# 0/1 Knapsack Blitz: Fastest Solver Wins

Exact 0/1 knapsack solver in pure Python 3.13 (standard library only).

`main.py` reads the batch from `/input/<id>.in` and writes one maximum
total value per case to `/output/<id>.out` (file I/O, never stdin/stdout).

## Strategy (variant C — hybrid dispatcher + branch-and-bound)

Per case, after filtering unusable items (weight > W, value 0) and taking
the all-fit shortcut (total usable weight ≤ W → answer is total value),
the dispatcher picks the cheapest exact method:

- **DP over capacities** (list-comprehension inner step) when `n·W` is smallest.
- **DP over values** (min weight per value) when `n·total value` is smallest.
- **Pareto frontier** first, then **meet-in-the-middle** (`bisect_right`, so a
  pair filling W exactly is found) when `n ≤ 30` and both DPs are big.
- **Branch-and-bound** (density order, fractional-knapsack bound via
  prefix sums + bisect, 400k node cap with DP fallback) when both DPs cost
  ≥ 600k cells, `30 < n ≤ 200`, and the capacity holds ≥ 8 items on average
  — there the fractional bound is nearly exact and B&B beats DP by 8–500×
  in benchmarks; otherwise DP wins.

No item is ever dropped for being "dominated": in 0/1 knapsack a dominated
item can still belong to the optimum together with its dominator
(e.g. A=(1,5), B=(1,4), W=2 → optimum 9 takes both).

## Referral

Built for the make.fun bounty
[u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313).
Referral code: `8dxq9bq0`.
