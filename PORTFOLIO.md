# Range | Quantitative scenario research

**Problem:** A financial probability number is hard to evaluate without seeing the assumptions behind it and checking how forecasts performed on previously unseen outcomes.

**Project:** Range is an educational research prototype that simulates price paths from historical data, compares three models, visualizes risk, evaluates walk-forward forecasts against a 50% baseline, and tests a simple entry rule. A local data service retrieves price histories; runs can be saved locally or exported with their inputs and seeds.

**Built with:** Python standard library, JavaScript, HTML, CSS, SVG, and Yahoo Finance's unofficial historical endpoint.

**How to demonstrate it:** Load an asset, change the simulation model, inspect the percentile range, then run walk-forward validation. Explain the Brier score, sample size, and how the historical evaluation differs from proof of future performance. On the Strategy tab, compare the rule with buy-and-hold and explain execution and cost assumptions.

**Engineering choices:** The numerical model is separate from the interface; fixed seeds enable repeatable scenarios; the service validates ticker input and caches results; automated checks cover models, chronological boundaries, interface flows, and data service behavior.

**Limits:** Conditional simulations are not verified real-world probabilities. Historical evaluation is vulnerable to overfitting if settings are repeatedly tuned on the same data. The current data source may be unreliable and is not established as licensed for a commercial product. The app is a local prototype, not a brokerage or investment adviser.

**Before publishing:** Add your name and your own account of the work you performed. Record your own demo and validation results. Do not claim profitability, accuracy, users, or production deployment unless you have actually verified them.
