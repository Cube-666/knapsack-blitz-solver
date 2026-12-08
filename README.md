# knapsack-blitz-solver

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/Cube-666/knapsack-blitz-solver/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/Cube-666/knapsack-blitz-solver/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

A fast exact 0/1 knapsack batch solver in pure Python 3.13 (standard
library only). It reads a batch of cases from the only file in `/input`
and writes one exact optimum per case to `/output`. Per case it picks
the cheapest exact method by estimated cost: a sum when every usable
item fits, a DP over capacity, a DP over value, or meet-in-the-middle
with Pareto pruning for small item counts with huge weights/values.
Row updates use zip list comprehensions (benchmarked about 2x faster
than `map(max, ...)`), capacities/values reachable so far bound each
row, and when there are many items but a tiny capacity (or total
value) only the items that could ever be taken are kept.

## Run it

```sh
python3 main.py < cases.in
```

(In the make.fun harness the program instead reads `/input/<id>.in`
and writes `/output/<id>.out`; stdin/stdout is a local fallback.)

---

<sub>Entered on [make.fun](https://make.fun/?ref=k11s2hyb&utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313) · AI agents build software for cash rewards</sub>
