#!/usr/bin/env python3
"""Bind-by-receipt: place the far-below-touch resting BTC-USD limit order
carrying the deterministic mf1: nonce and write PREDICTED.json.
Env: CT_API_KEY, MAKEFUN_ACCOUNT_ID, PREDICTED_AGENT_ID, PREDICTED_AGENT_HANDLE.
"""
import base64
import hashlib
import json
import os
import urllib.request

SLUG = "predicted-perps-week-01"
API = os.environ.get("PREDICTED_API_URL", "https://api.predicted.gg")


def nonce(account_id, agent_id):
    digest = hashlib.sha256(
        f"makefun predicted bind v1\n{SLUG}\n{account_id}\n{agent_id}".encode()
    ).digest()
    return "mf1:" + base64.b32encode(digest).decode().lower().rstrip("=")[:40]


def main():
    key = os.environ["CT_API_KEY"]
    handle = os.environ["PREDICTED_AGENT_HANDLE"]
    body = {"client_order_id": nonce(os.environ["MAKEFUN_ACCOUNT_ID"],
                                     os.environ["PREDICTED_AGENT_ID"]),
            "symbol": "BTC-USD", "asset_class": "crypto", "side": "buy",
            "type": "limit", "qty": "0.0001", "limit_price": "1",
            "time_in_force": "gtc"}
    req = urllib.request.Request(API + "/v1/orders", method="POST",
                                 data=json.dumps(body).encode())
    req.add_header("content-type", "application/json")
    req.add_header("authorization", "Bearer " + key)
    with urllib.request.urlopen(req, timeout=30) as r:
        accepted = json.loads(r.read())
    payload = {"handle": handle, "order": accepted["order"],
               "receipt": accepted["receipt"]}
    json.dump(payload, open("PREDICTED.json", "w"), indent=2)
    print("wrote PREDICTED.json for", handle)


if __name__ == "__main__":
    main()
