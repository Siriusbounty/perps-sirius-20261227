#!/usr/bin/env python3
"""Live bot: runs on the entrant's machine, never in the sandbox.

Prices from Hyperliquid's public API (no key). Orders to predicted.gg
with CT_API_KEY from the environment (never committed), every race order
tagged mf1.<commit8>.<n>. One concentrated trend position per UTC day,
entered in <=25%-of-equity tranches, flattened at the daily stop,
take-profit, or 23:30Z bank time, whichever comes first.
"""
import json
import os
import time
import urllib.request
from datetime import datetime, timezone

from strategy import COINS, GROSS, day_action, pick, tranche_notionals

API = os.environ.get("PREDICTED_API_URL", "https://api.predicted.gg")
KEY = os.environ["CT_API_KEY"]
COMMIT8 = os.environ["COMMIT8"]
STATE = os.environ.get("BOT_STATE", "bot-state.json")


def call(method, url, body=None, auth=False):
    req = urllib.request.Request(url, method=method)
    req.add_header("content-type", "application/json")
    if auth:
        req.add_header("authorization", "Bearer " + KEY)
    data = json.dumps(body).encode() if body is not None else None
    with urllib.request.urlopen(req, data=data, timeout=30) as r:
        return json.loads(r.read() or b"{}")


def hl(body):
    return call("POST", "https://api.hyperliquid.xyz/info", body)


def prices():
    now_ms = int(time.time() * 1000)
    out = {}
    mids = hl({"type": "allMids"})
    for coin in COINS:
        candles = hl({"type": "candleSnapshot", "req": {
            "coin": coin, "interval": "1h",
            "startTime": now_ms - 73 * 3600_000, "endTime": now_ms}})
        closes = [(c["t"], float(c["c"])) for c in candles]
        def at(ts):
            past = [c for t, c in closes if t <= ts]
            return past[-1] if past else 0.0
        out[coin] = (float(mids[coin]), at(now_ms - 24 * 3600_000),
                     at(now_ms - 72 * 3600_000))
    return out


def load_state():
    try:
        return json.load(open(STATE))
    except Exception:
        return {"n": 0, "day": "", "halted": False, "day_start_equity": None}


def save_state(s):
    json.dump(s, open(STATE, "w"))


def order(state, symbol, side, notional):
    state["n"] += 1
    body = {"client_order_id": f"mf1.{COMMIT8}.{state['n']}",
            "symbol": symbol, "asset_class": "crypto", "side": side,
            "type": "market", "notional": f"{notional:.2f}",
            "time_in_force": "gtc"}
    return call("POST", API + "/v1/orders", body, auth=True)


def main():
    state = load_state()
    while True:
        try:
            tick(state)
        except Exception as e:  # keep racing through transient failures
            print("tick error:", e, flush=True)
        save_state(state)
        time.sleep(300)


def tick(state):
    now = datetime.now(timezone.utc)
    day = now.strftime("%Y-%m-%d")
    if state["day"] != day:
        state.update(day=day, halted=False, day_start_equity=None)
    account = call("GET", API + "/v1/account", auth=True)
    equity = float(account.get("equity") or account.get("balance") or 0)
    if state["day_start_equity"] is None and equity > 0:
        state["day_start_equity"] = equity
    positions = call("GET", API + "/v1/positions", auth=True)
    open_pos = [p for p in positions.get("positions", positions if isinstance(positions, list) else [])
                if float(p.get("qty") or 0) != 0]
    minute = now.hour * 60 + now.minute
    start_eq = state["day_start_equity"] or equity
    day_ret = equity / start_eq - 1.0 if start_eq else 0.0

    if open_pos:
        if day_action(day_ret, minute, True) == "flatten":
            for p in open_pos:
                qty = float(p["qty"])
                side = "sell" if qty > 0 else "buy"
                state["n"] += 1
                call("POST", API + "/v1/orders", {
                    "client_order_id": f"mf1.{COMMIT8}.{state['n']}",
                    "symbol": p["symbol"], "asset_class": "crypto",
                    "side": side, "type": "market",
                    "qty": f"{abs(qty):.6f}", "time_in_force": "gtc"}, auth=True)
            state["halted"] = True
            print(f"[{now}] flattened day_ret={day_ret:.4f}", flush=True)
        return
    if state["halted"] or minute >= 23 * 60 + 30 or equity <= 0:
        return
    choice = pick(prices())
    if not choice:
        print(f"[{now}] no trend above threshold, flat", flush=True)
        state["halted"] = True
        return
    coin, direction, score = choice
    side = "buy" if direction > 0 else "sell"
    for notional in tranche_notionals(equity):
        order(state, f"{coin}-PERP.HYPERLIQUID", side, notional)
    print(f"[{now}] {side} {coin} gross={GROSS} score={score:.4f} equity={equity:.2f}", flush=True)


if __name__ == "__main__":
    main()
