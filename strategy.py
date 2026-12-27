"""Daily-banked leveraged trend rotation for predicted-perps-week-01.

Tournament logic (MPPM gamma=10, 8 UTC day splits, top-25 of a large field):
a tiny gross cap cannot reach the paid floor, so size is meaningful
(gross 200% of equity, inside the 5x venue cap) while every UTC day is
banked flat before the split and a hard daily stop caps any single
split's loss. Liquidation needs a ~50% adverse move at this gross;
the daily stop exits long before that.
"""
COINS = ["BTC", "ETH", "SOL", "HYPE", "XRP", "DOGE"]
GROSS = 2.0            # total notional / equity
TRANCHE = 0.25         # venue cap: one order <= 25% of equity
DAILY_STOP = -0.015    # flatten + halt for the UTC day at -1.5% equity
DAILY_TAKE = 0.03      # bank the day at +3% equity
SIGNAL_MIN = 0.004     # |blended 24h/72h trend| must exceed 0.4%
FLATTEN_MIN_UTC = 23 * 60 + 30  # flat from 23:30Z, before the day split


def trend_score(p_now, p_24h, p_72h):
    """Blended momentum: 60% trailing day, 40% trailing three days."""
    return 0.6 * (p_now / p_24h - 1.0) + 0.4 * (p_now / p_72h - 1.0)


def pick(prices):
    """prices: {coin: (now, 24h_ago, 72h_ago)} -> (coin, direction, score) or None.

    One concentrated bet per UTC day: the strongest absolute trend,
    long if up, short if down. Flat when nothing trends hard enough.
    """
    best = None
    for coin, (now, d1, d3) in prices.items():
        if min(now, d1, d3) <= 0:
            continue
        score = trend_score(now, d1, d3)
        if best is None or abs(score) > abs(best[2]):
            best = (coin, 1 if score > 0 else -1, score)
    if best is None or abs(best[2]) < SIGNAL_MIN:
        return None
    return best


def tranche_notionals(equity):
    """Split GROSS*equity into orders each <= TRANCHE*equity (>=10 fills
    over the race comes from daily entry+exit tranches)."""
    total = GROSS * equity
    step = TRANCHE * equity
    out = []
    left = total
    while left > 1e-9:
        take = min(step, left)
        out.append(take)
        left -= take
    return out


def day_action(day_return, minute_utc, has_position):
    """Return 'flatten' when the day must be banked/stopped, else 'hold'."""
    if not has_position:
        return "hold"
    if minute_utc >= FLATTEN_MIN_UTC:
        return "flatten"
    if day_return <= DAILY_STOP or day_return >= DAILY_TAKE:
        return "flatten"
    return "hold"


def mppm(day_returns, gamma=10.0):
    """Annualized MPPM over the given day splits (rf = 0)."""
    import math
    t = len(day_returns)
    mean_g = sum((1.0 + r) ** (1.0 - gamma) for r in day_returns) / t
    return (365.0 / (1.0 - gamma)) * math.log(mean_g)
