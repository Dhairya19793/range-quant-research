# Range: market scenario research lab

Range is a local research prototype for comparing simulated price distributions, testing forecasts against unseen historical outcomes, and exploring a simple trading rule. It combines a Python market-data service with a browser-based JavaScript simulation engine. The included sample data is synthetic.

**The percentages are conditional model outputs, not verified real-world probabilities. This is an educational prototype, not investment advice or a production trading system.** No accuracy or profitability has been established.

## Run on a Mac

1. Double-click `Start.command`. It starts a local Python server and opens the site.
2. Keep its Terminal window open while using the site. Press Control-C to stop the server.
3. Select Stocks, Metals, or Crypto; choose an asset and click **Load selected asset**. The simulation runs automatically. The sample dataset works without network access.

If you already have an older version of the server running, stop it and restart `Start.command`. You can also run `python3 server.py` from the repository folder and open `http://127.0.0.1:8765`. Requires Python 3.9+; no additional Python packages are required. The local site is not a publicly deployed service.

## Using the workspace

- **Overview:** Simulate 5,000 paths and inspect the 10th, 50th, and 90th percentiles using the day slider.
- **Risk:** See simulated probability of loss beyond 10%, 95% value at risk, 95% expected shortfall, and median path maximum drawdown. Run a hypothetical immediate shock and volatility multiplier.
- **Model comparison:** Compare independent historical bootstrap, 5-day block bootstrap, and geometric Brownian motion. Each uses 1,500 seeded paths.
- **Validation:** Run non-overlapping walk-forward forecasts, compare Brier score with a constant 50% baseline, inspect calibration buckets, and check 80% interval coverage. A small number of cases is not strong evidence of calibration. Each forecast uses 500 seeded paths.
- **Strategy:** When the modeled upside probability meets the selected threshold, enter on the following daily close and exit after the chosen horizon. The rule has one position at a time, uses 500 paths per decision, and applies the selected basis-point cost to both entry and exit. Compare return with buy-and-hold over the same evaluation period. The benchmark excludes costs; portfolio drawdown uses daily marked prices. Price execution is an approximation, and adjusted data is used as a total-return proxy.
- **Save and export:** Save one scenario locally in the browser, restore it later, or export a JSON snapshot with input prices, parameters, seed and path counts. Validation and strategy results can be rerun from that snapshot's inputs; exported JSON is not currently importable.

To use your own data, upload a CSV with `date,close` headers, ISO dates, unique dates and positive prices (at least 31 rows). The app sorts dates and processes the file locally. Uploaded prices are displayed in USD; adjust for splits and dividends consistently. Some historical-window/horizon combinations require more rows for validation or strategy testing.

## Data and assumptions

The local Python service retrieves daily history from an unofficial Yahoo Finance endpoint and caches successful price histories for five minutes in memory. Service availability, coverage, rate limits, revisions and data licensing can change. The final daily bar may be delayed or incomplete. International tickers may require an exchange suffix. Gold and silver are **futures**, not physical or spot prices; crypto prices are USD pairs. A daily period is normally one trading session for equities and futures, and a calendar day for crypto.

Yahoo histories are adjusted for corporate actions and scaled so the last modeled price equals the latest reported unadjusted close. Past adjusted prices are not directly executable. The simple model cannot capture all real-world outcomes, changing regimes, future shocks outside the sample, intraday fills, liquidity, taxes, or market impact. The walk-forward test is historical evaluation, not independent evidence after repeated tuning on the same dataset. Stress scenarios are assumptions, not predictions.

The UI's probability threshold is an experimental rule and is not personalized advice or a recommendation to buy. The project does not execute trades, connect to brokerage accounts, or make claims of profitability.

## Architecture

- `index.html`: responsive dark research interface and asset controls.
- `research.js`: deterministic simulation, risk, walk-forward evaluation and strategy functions.
- `analysis.js`: research views, user interactions and local snapshots.
- `server.py`: HTTP server, price-history/search endpoints and bounded in-memory cache. It binds to localhost for local use and to the hosting port when `PORT` is set.
- `tests/`: numerical, interface-flow and service checks.

Simulations use log returns and a fixed pseudorandom seed. Bootstrap samples individual daily returns with replacement; block bootstrap samples five consecutive returns per block; GBM samples normally distributed log returns using the historical mean and sample standard deviation. Validation makes non-overlapping forecasts using only the previous window. Brier score averages `(forecast - actual)^2`, with actual equal to 1 for a rise and 0 otherwise.

## Verification

```bash
node tests/research.test.js
node tests/interface.test.js
python3 -m unittest discover -s tests -p 'test_*.py' -v
```

The tests cover deterministic paths, model ordering, flat prices, risk shocks, chronological validation, trading costs, interface state, input rejection, price adjustment, and caching. Interface tests run with a simulated DOM; they are not a substitute for testing in real browsers and devices.

## Portfolio and possible next steps

Show the overview and validation pages in a short demo, explain why model outputs depend on assumptions, and discuss what the historical tests do and do not prove. Use actual measured test results rather than inventing accuracy or user counts. Good next steps include a licensed market-data provider, browser-based accessibility and responsive testing, stronger statistical evaluation with longer datasets, and a proper hosted deployment with monitoring and security review. Do not publish or redistribute provider data without checking the relevant rights.

## Hosting

For a Render web service, choose the Python runtime, use `python3 --version` as the build command and `python3 server.py` as the start command. Render sets `PORT`, and the service binds to `0.0.0.0`. The app is a demonstration, not hardened production infrastructure. Its unofficial Yahoo Finance source can fail or restrict access; verify data rights and availability before public or commercial use.
