"""
Rank funds / trading firms by weekly balance change with the Arkham API, separate
real trades from price-only moves, then pull counterparties for the real movers.

Source: verbatim from the blog post
https://www.scalolabs.com/blog/web3-analytics/arkham-api-portfolio-tracking-rank-funds-and-trading-firms-by-weekly-balance-change
(the "everything stitched into one script" block).

Changes vs the post (nothing else is altered):
  1. API_KEY is read from the ARKHAM_API_KEY environment variable
     (falls back to the post's "YOUR_API_KEY" placeholder).
  2. The "\n" inside the final print(f"...") was restored; the blog page
     rendering had collapsed it into a literal line break.

Requires: pip install requests
"""

import os
import requests
import time

API_KEY = os.environ.get("ARKHAM_API_KEY", "YOUR_API_KEY")
HEADERS = {"API-Key": API_KEY}
INTERVAL = "7d"
BALANCE_MIN = 50000000
LIMIT = 20

# Step 1: see what categories exist (informational, run once)
resp = requests.get(
    "https://api.arkm.com/intelligence/entity_types",
    headers=HEADERS,
)
resp.raise_for_status()
print(f"Entity types available: {resp.json()[:12]}...")

def get_balance_changes(order_dir):
    resp = requests.get(
        "https://api.arkm.com/intelligence/entity_balance_changes",
        params={
            "entityTypes": "fund",
            "interval": INTERVAL,
            "balanceMin": BALANCE_MIN,
            "orderBy": "balanceUsdChange",
            "orderDir": order_dir,
            "limit": LIMIT,
        },
        headers=HEADERS,
    )
    resp.raise_for_status()
    return resp.json()

# Step 2: rank the biggest gainers and biggest losers
gainers = get_balance_changes("desc")
losers = get_balance_changes("asc")
movers = gainers + losers

print(f"Pulled {len(gainers)} gainers and {len(losers)} losers")

# Step 3: separate real trades from price-only swings
real_movers = []
price_only = []

for entity in movers:
    traded = False
    for token in entity.get("tokenBalances", []):
        if token["balanceUnit"] != token["prevBalanceUnit"]:
            traded = True
            break
    (real_movers if traded else price_only).append(entity)

print(f"Real trades: {len(real_movers)}, price-only moves: {len(price_only)}")

# Step 4: for the real movers, check who they traded with
counterparty_map = {}

for entity in real_movers:
    resp = requests.get(
        f"https://api.arkm.com/counterparties/entity/{entity['entityId']}",
        params={"timeLast": INTERVAL, "limit": 8},
        headers=HEADERS,
    )
    if resp.status_code != 200:
        print(f"  skipped {entity['entityName']}: {resp.status_code}")
        continue

    counterparty_map[entity["entityId"]] = resp.json()
    time.sleep(1.1)  # this endpoint is rate limited to 1 call/second

# Step 5: print a ranked summary
print(f"\n{'Entity':25} {'Balance Change':>18}  Traded?")
print("-" * 60)
for entity in sorted(movers, key=lambda e: e["balanceUsd"] - e["prevBalanceUsd"], reverse=True):
    change = entity["balanceUsd"] - entity["prevBalanceUsd"]
    traded = entity in real_movers
    print(f"{entity['entityName'][:25]:25} {change:>18,.2f}  {'yes' if traded else 'price only'}")
