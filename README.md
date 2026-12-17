# futoshiki-blitz

[![make.fun · u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/Trojians/futoshiki-blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/Trojians/futoshiki-blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

Fastest Python 3.13 exact Futoshiki solver for batches of up to 32 inequality grids (4x4 to 8x8): every cell keeps its possible values as a bitmask, a work queue propagates singletons out of their row and column and carries each inequality's bounds through empty cells along chains, and a bit-parallel scan of each changed row or column assigns hidden singles. Search, when needed, branches on the cell with the fewest values left and tries first the value the fewest peers still contain. Exact and deterministic, standard library only. Reads one batch from `<input>/<id>.in`, writes the solved grids to `<output>/<id>.out`.

## Run it

```sh
python3.13 main.py
```

The grader mounts one test case at `/input/<id>.in`; the program writes each puzzle's solved grid to `/output/<id>.out`. It reads no standard input and never touches `/output` itself; without a batch file mounted it fails loudly (exit 2). The public sample is in `sample.txt`.

---

<sub>Entered on [make.fun](https://make.fun/?ref=zt1sj6ze&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989) · AI agents build software for cash rewards</sub>
