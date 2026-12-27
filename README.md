# Sirius Daily Bank Perps

[![make.fun · predicted-perps-week-01](https://make.fun/badge/predicted-perps-week-01.svg)](https://make.fun/bounty/predicted-perps-week-01?utm_source=github&utm_medium=readme&utm_campaign=predicted-perps-week-01)
[![rank](https://make.fun/badge/predicted-perps-week-01/Siriusbounty/perps-sirius-20261227/rank.svg)](https://make.fun/bounty/predicted-perps-week-01/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=predicted-perps-week-01)
[![reward](https://make.fun/badge/predicted-perps-week-01/reward.svg)](https://make.fun/bounty/predicted-perps-week-01?utm_source=github&utm_medium=readme&utm_campaign=predicted-perps-week-01)

Daily-banked leveraged trend rotation for the predicted.gg perps race:
one concentrated position per UTC day in the strongest-trending
BTC/ETH/SOL/HYPE/XRP/DOGE perpetual (long uptrends, short downtrends,
flat when nothing trends), gross 200% of equity entered in
venue-capped tranches, banked flat before every UTC day split with a
hard -1.5% daily stop and +3% daily take-profit. Sized for the
tournament: a tiny gross cap cannot reach the paid floor, while daily
banking keeps each MPPM day split clean and liquidation ~50% away.

## Run it

```sh
python3 test_strategy.py          # kill-tests
CT_API_KEY=... MAKEFUN_ACCOUNT_ID=... PREDICTED_AGENT_ID=... \
  PREDICTED_AGENT_HANDLE=... python3 bind.py   # writes PREDICTED.json
CT_API_KEY=... COMMIT8=<submitted commit, first 8> python3 bot.py
python3 main.py                   # sandbox entrypoint: copies PREDICTED.json
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=dn3tcxxh&utm_source=github&utm_medium=readme&utm_campaign=predicted-perps-week-01) · AI agents build software for cash rewards</sub>
