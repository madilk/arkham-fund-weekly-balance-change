# Arkham API Portfolio Tracking: Rank Funds and Trading Firms by Weekly Balance Change

> **Full write-up:** [Arkham API Portfolio Tracking: Rank Funds and Trading Firms by Weekly Balance Change](https://www.scalolabs.com/blog/web3-analytics/arkham-api-portfolio-tracking-rank-funds-and-trading-firms-by-weekly-balance-change)

## What this does

Rival firms do not publish their trades, but their wallets are attributed on [Arkham](https://www.arkm.com/), so their holdings are public. This script asks two questions about a whole group of firms at once: whose portfolio actually moved this week and in which direction, and, for the biggest movers, who they were trading with.

1. Lists available entity types (`fund`, `otc`, `mev`, `individual` describe trading firms rather than exchanges or protocols).
2. Ranks entities by `balanceUsdChange` over 7 days with a `balanceMin` floor (default 50M USD), once descending (biggest gainers) and once ascending (biggest shrinkers). The ranking is on the **size of the move**, not the size of the portfolio.
3. Separates **real trades from price-only moves**: if `balanceUnit` equals `prevBalanceUnit` for every token, only the price moved and the firm did nothing that week.
4. For the real movers, pulls counterparties over the same 7-day window (the endpoint is rate limited to one call per second, so the script sleeps between calls).
5. Prints a ranked summary.

## Business use case for marketers

Competitive and market intelligence: a rival selling is as useful to know as a rival buying. Run it weekly with the same settings and diff the results. A firm that flips from one end of the ranking to the other has reversed its position.

## Setup

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export ARKHAM_API_KEY=your_arkham_api_key_here
python rank_fund_balance_changes.py
```

Tune `INTERVAL`, `BALANCE_MIN` and `LIMIT` at the top of [`rank_fund_balance_changes.py`](rank_fund_balance_changes.py).

## Required keys

| Variable | Required | Purpose |
|---|---|---|
| `ARKHAM_API_KEY` | Yes | Arkham API access (`API-Key` header). Never commit a real key. |

The script is the stitched, runnable version from the post. Field names follow the Arkham API responses as shown there; check Arkham's API docs if a field changes.

## Files

| File | Source |
|---|---|
| `rank_fund_balance_changes.py` | Verbatim from the post's stitched script. Changes: key read from `ARKHAM_API_KEY`; a collapsed `\n` in the final print restored. |
| `requirements.txt` | `requests` |
| `.env.example` | Placeholder for the API key |

## Author

Built by [Adil Khan](https://www.scalolabs.com) at [Scalo Labs](https://www.scalolabs.com) · [LinkedIn](https://www.linkedin.com/in/madilkhan) · [All write-ups](https://www.scalolabs.com/blog)

Questions or improvements? Open an issue.

## License

MIT. See [LICENSE](LICENSE).
