"""Kill-tests: sizing math, signal, banking rules, MPPM vs baselines."""
from strategy import (DAILY_STOP, GROSS, day_action, mppm, pick,
                      tranche_notionals, trend_score)

# signal: strongest absolute trend wins, direction follows sign
p = {"BTC": (101, 100, 100), "ETH": (97, 100, 100), "SOL": (100.1, 100, 100)}
coin, direction, score = pick(p)
assert (coin, direction) == ("ETH", -1), (coin, direction)
assert pick({"BTC": (100.1, 100, 100)}) is None  # below threshold: flat
assert abs(trend_score(110, 100, 100) - 0.10) < 1e-9

# tranches respect the 25%-of-equity venue cap and sum to gross
parts = tranche_notionals(100_000)
assert all(x <= 25_000 + 1e-9 for x in parts)
assert abs(sum(parts) - GROSS * 100_000) < 1e-6
assert len(parts) >= 8  # entry tranches alone; exits add the rest of >=10 fills

# banking: stop, take-profit and 23:30Z all flatten; midday hold otherwise
assert day_action(DAILY_STOP, 600, True) == "flatten"
assert day_action(0.03, 600, True) == "flatten"
assert day_action(0.001, 23 * 60 + 30, True) == "flatten"
assert day_action(0.001, 600, True) == "hold"
assert day_action(-0.05, 600, False) == "hold"

# MPPM: flat = 0 (cash par), steady gains beat one lump, losses hurt steep
assert abs(mppm([0.0] * 8)) < 1e-12
steady = mppm([0.003] * 6 + [0.0, 0.0])
lump = mppm([0.018] + [0.0] * 7)
assert steady > lump > 0, (steady, lump)
assert mppm([-0.015] * 6 + [0, 0]) < -4  # repeated stop-outs are ruinous: halt discipline matters

# tournament sizing: tiny gross cannot reach a paid-place return.
# Rank-25 banked +0.63% on day one; at 3% gross that needs a +21% coin move.
assert 0.0063 / 0.03 > 0.20
# At 200% gross a +0.75% trend day banks +1.5% equity (before costs).
assert abs(GROSS * 0.0075 - 0.015) < 1e-12
# Liquidation distance at 200% gross is a ~50% adverse move; stop is -0.75% coin.
assert abs(DAILY_STOP / GROSS + 0.0075) < 1e-12

print("kill-tests PASS: signal, tranches, banking, MPPM, sizing")
print(f"steady +0.3%x6 MPPM={steady:.3f}  lump +1.8%x1 MPPM={lump:.3f}  flat=0")
