# 0/1 Knapsack Blitz: Fastest Solver Wins

[![make.fun bounty](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/anko65126/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/anko65126/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

An exact 0/1 knapsack solver that picks, case by case, the cheapest
exact method for that case's shape: the total value when every usable
item fits, meet in the middle for few items, a DP over capacities for
small capacities, a DP over values for small total values, and a
Pareto frontier otherwise. Items are compressed per weight or per
value before the DP, and each DP touches only its reachable prefix.

Entry for the make.fun bounty [0/1 Knapsack Blitz: Fastest Solver Wins](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313).

## Run it

```bash
python3 main.py
```

Reads the batch at `/input/<id>.in` and writes one exact answer per
case to `/output/<id>.out`. Python 3.13, standard library only, no
network. Deterministic: both runs write the same answers.

---

Built for [make.fun](https://make.fun/?ref=m2a7shmr&campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313) bounties.
