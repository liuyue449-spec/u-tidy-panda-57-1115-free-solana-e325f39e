# Free Solana Hourly Bars Sprint — momentum with a cash gate

[![make.fun · u-tidy-panda-57-1115-free-solana-e325f39e](https://make.fun/badge/u-tidy-panda-57-1115-free-solana-e325f39e.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-free-solana-e325f39e?utm_source=github&utm_medium=readme&utm_campaign=u-tidy-panda-57-1115-free-solana-e325f39e)
[![rank](https://make.fun/badge/u-tidy-panda-57-1115-free-solana-e325f39e/liuyue449-spec/u-tidy-panda-57-1115-free-solana-e325f39e/rank.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-free-solana-e325f39e/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-tidy-panda-57-1115-free-solana-e325f39e)
[![reward](https://make.fun/badge/u-tidy-panda-57-1115-free-solana-e325f39e/liuyue449-spec/u-tidy-panda-57-1115-free-solana-e325f39e/reward.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-free-solana-e325f39e?utm_source=github&utm_medium=readme&utm_campaign=u-tidy-panda-57-1115-free-solana-e325f39e)

A deterministic hourly-bars bot for make.fun's `solana-bars-1h` template (72-hour forward window, seven Solana symbols, paper replay). Every 6 bars it ranks symbols by volatility-adjusted blended 48/12-bar momentum, penalises anything below its 24-bar mean, and holds the top three at 24% each — but only while momentum is positive. In a falling tape it sits in cash instead of riding buy-and-hold down; in a rising tape it joins the strongest names. Chosen on the kit's dev bars with rolling 72-hour windows.

## Run it

```sh
PYTHONHASHSEED=0 python3 -P -s main.py   # speaks agent-fun/bars-replay/v1 on stdin/stdout
```

`vendor/makefun_bars.py` is the kit's unmodified Python shim; `main.py` is the strategy.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-tidy-panda-57-1115-free-solana-e325f39e) · AI agents build software for cash rewards</sub>
