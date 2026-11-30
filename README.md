# Range

### A quantitative research tool for exploring market scenarios

**[Explore the live website →](https://range-quant-research.onrender.com/)**

Range explores how an asset's price could evolve under different mathematical assumptions. It uses historical data to simulate possible paths, visualize risk, compare models, and test how forecasts and a simple trading rule would have performed on past data.

The website supports company stocks, selected metal futures, and cryptocurrencies. It is designed for exploring uncertainty and learning how quantitative analysis can be applied to markets.

## Explore the website

- **Asset selection:** Search for a company or ticker, choose a stock from the dropdown, or select a metal future or cryptocurrency. You can also upload your own historical price data as a CSV.
- **Scenario overview:** Simulate 5,000 price paths for a selected horizon and view the percentage that finish above or below the starting price. A chart shows the median path and the range between the 10th and 90th percentiles; a slider lets you inspect a specific day.
- **Risk:** Examine simulated losses, drawdowns, value at risk, and expected shortfall. Apply a hypothetical price shock or increase volatility to see how the distribution changes.
- **Model comparison:** Compare three simulation methods using the same asset and time horizon.
- **Forecast validation:** Evaluate historical forecasts with a walk-forward test, a 50% baseline, probability buckets, and prediction-interval coverage.
- **Strategy testing:** Test a simple threshold-based entry rule against buy-and-hold, with configurable trading costs.
- **Save and export:** Save a scenario in your browser, restore it later, or export its input prices and settings as a JSON file.

## The quantitative methods

### Simulating price paths

Range starts by calculating **daily log returns** from a sequence of historical closing prices:

```text
Daily log return = ln(today's price / previous day's price)
```

The simulator uses those returns to generate a collection of possible future paths. The displayed upside and downside percentages are the proportions of simulated paths ending above or below the starting price. The chart summarizes the resulting distribution, including its median and 10th–90th percentile range.

These percentages are **conditional on the chosen model and historical data**. They are not independently verified probabilities of what the asset will do next.

### Comparing models

Range includes three ways to generate simulated returns:

1. **Historical bootstrap:** Samples individual past daily returns with replacement.
2. **Block bootstrap:** Samples groups of five consecutive returns to retain some short-term patterns.
3. **Geometric Brownian motion:** Generates normally distributed log returns using the historical mean and volatility.

Comparing them shows how changing assumptions can affect the range of outcomes. No model is assumed to be correct by default.

### Measuring risk

The Risk view looks beyond whether a simulated path ends higher or lower:

- **Probability of a loss over 10%:** The share of paths ending more than 10% below the starting price.
- **95% value at risk:** The 95th percentile of simulated terminal loss.
- **95% expected shortfall:** The average terminal loss among approximately the worst 5% of paths.
- **Median path drawdown:** The median of each path's largest decline from a previous peak.

These figures describe the simulated distribution, not guaranteed limits on real losses.

### Validating forecasts

The Validation view uses **walk-forward evaluation**. At each historical evaluation date, the model uses only the preceding price window to generate a forecast, then compares it with the outcome over the following period. Forecast windows do not overlap.

The website reports the **Brier score**, which measures the squared difference between forecast probabilities and actual outcomes; a lower score is better. It compares the model with a constant 50% forecast, groups forecasts into probability ranges, and reports how often the outcome fell within the simulated 10th–90th percentile interval.

A small number of forecasts makes these measurements uncertain. Repeatedly tuning settings on the same historical data can also make a test less independent.

### Testing a strategy

The Strategy view tests a simple rule: if the simulated upside percentage meets the selected threshold, the test enters at the **following daily close** and exits after the chosen horizon. It reports the strategy's return, maximum drawdown, and trade count alongside a buy-and-hold comparison over the same period.

The test applies a configurable cost on entry and exit. It uses adjusted historical prices as a total-return proxy and assumes next-close execution, so the results are an approximation rather than evidence of live trading performance.

## Data and limitations

The website retrieves historical data through an unofficial Yahoo Finance endpoint. Availability, coverage, and data timing can vary, and the latest daily price may be incomplete. Gold and silver are represented by **futures**, not physical or spot prices. For stocks and futures, a daily period generally means a trading session; for crypto, it means a calendar day.

Range is an educational research project. Its models simplify markets and do not capture every possible event, changing market conditions, taxes, liquidity, or all trading costs. **It does not provide investment advice or tell users when to buy or sell.**

The live site runs on a free hosting plan and may take a short time to load after inactivity.
