# Quick Start Guide - Financial Analysis System

## 5-Minute Setup

### Step 1: Install Dependencies
```bash
pip install yfinance pandas numpy scipy
```

### Step 2: Run Full Analysis
```bash
python controlportfolio01.py --sample 20
```

This will:
- ✅ Fetch 5 years of data for 20 test instruments
- ✅ Calculate all metrics at 6 timeframes
- ✅ Generate CSV reports
- ✅ Complete in ~5-10 minutes

### Step 3: Check Results
```
metrics_reports/combined_reports/portfolio_analysis_combined_YYYYMMDD_HHMMSS.csv
```

---

## Common Use Cases

### 1. Analyze Specific Stocks

```python
from data_fetcher import HistoricalDataFetcher
from metrics_calculator import MetricsCalculator
from timeframe_aggregator import TimeframeAggregator

# Fetch data
fetcher = HistoricalDataFetcher(years=5)
data = fetcher.fetch_multiple_instruments({
    'Apple': 'AAPL',
    'Microsoft': 'MSFT',
    'Tesla': 'TSLA',
})

# Get market benchmark
market_data = fetcher.fetch_instrument_data('^GSPC', 'S&P 500')

# Calculate metrics
aggregator = TimeframeAggregator(risk_free_rate=0.05)
for ticker, df in data.items():
    metrics = aggregator.calculate_all_timeframes(
        df['Close'],
        market_prices=market_data['Close'],
        instrument_name=ticker
    )
    print(f"\n{ticker}:")
    print(f"  Annual Sharpe Ratio: {metrics['annual'].get('sharpe_ratio', 'N/A'):.2f}")
    print(f"  Max Drawdown: {metrics['annual'].get('max_drawdown', 'N/A'):.2%}")
    print(f"  CAGR: {metrics['annual'].get('cagr', 'N/A'):.2%}")
```

### 2. Compare Two Assets

```python
import yfinance as yf
from metrics_calculator import MetricsCalculator

calc = MetricsCalculator(risk_free_rate=0.05)

# Asset 1: Tech ETF
tech_etf = yf.download('QQQ', period='5y', progress=False)['Close']
metrics_tech = calc.calculate_all_metrics(tech_etf, years=5)

# Asset 2: Bond ETF
bond_etf = yf.download('BND', period='5y', progress=False)['Close']
metrics_bonds = calc.calculate_all_metrics(bond_etf, years=5)

print("QQQ (Tech):")
print(f"  Sharpe Ratio: {metrics_tech.get('sharpe_ratio', 'N/A'):.2f}")
print(f"  Volatility: {metrics_tech.get('volatility', 'N/A'):.2%}")

print("\nBND (Bonds):")
print(f"  Sharpe Ratio: {metrics_bonds.get('sharpe_ratio', 'N/A'):.2f}")
print(f"  Volatility: {metrics_bonds.get('volatility', 'N/A'):.2%}")
```

### 3. Analyze Your Portfolio

```python
import yfinance as yf
import pandas as pd
from metrics_calculator import MetricsCalculator

# Your portfolio
portfolio = {
    'AAPL': 0.30,   # 30%
    'VOO': 0.50,    # 50%
    'BND': 0.20,    # 20%
}

# Fetch data
prices = {}
for ticker in portfolio.keys():
    prices[ticker] = yf.download(ticker, period='5y', progress=False)['Close']

# Calculate portfolio returns
portfolio_returns = sum(
    returns * weight for ticker, weight in portfolio.items()
    if (returns := MetricsCalculator.calculate_returns(prices[ticker]))
)

# Analyze
calc = MetricsCalculator()
metrics = {
    'sharpe_ratio': calc.sharpe_ratio(portfolio_returns),
    'volatility': calc.volatility(portfolio_returns),
    'max_drawdown': calc.max_drawdown(
        (1 + portfolio_returns).cumprod()
    ),
}

print("Portfolio Metrics:")
for key, value in metrics.items():
    print(f"  {key}: {value:.2%}" if isinstance(value, float) else f"  {key}: {value}")
```

### 4. Run CAPM Analysis

```python
import yfinance as yf
from capm_analyzer import CAPMAnalyzer

analyzer = CAPMAnalyzer(risk_free_rate=0.05)

# Asset and market
asset_prices = yf.download('AAPL', period='5y', progress=False)['Close']
market_prices = yf.download('^GSPC', period='5y', progress=False)['Close']

asset_returns = analyzer.calculate_returns(asset_prices)
market_returns = analyzer.calculate_returns(market_prices)

# Run CAPM
capm = analyzer.run_capm_regression(asset_returns, market_returns)

print("CAPM Analysis - Apple:")
print(f"  Alpha: {capm.get('alpha', 'N/A'):.2%}")
print(f"  Beta: {capm.get('beta', 'N/A'):.2f}")
print(f"  R-squared: {capm.get('r_squared', 'N/A'):.2%}")
print(f"  Correlation: {capm.get('correlation', 'N/A'):.2f}")
```

### 4B. Scenario Analysis (What-If Analysis)

```python
import yfinance as yf
from scenario_sensitivity_analysis import ScenarioAnalyzer
from metrics_calculator import MetricsCalculator

# Get data
aapl_prices = yf.download('AAPL', period='5y', progress=False)['Close']
spy_prices = yf.download('^GSPC', period='5y', progress=False)['Close']

# Calculate returns and beta
calc = MetricsCalculator(risk_free_rate=0.05)
aapl_returns = calc.calculate_returns(aapl_prices)
spy_returns = calc.calculate_returns(spy_prices)
beta = calc.calculate_beta(aapl_returns, spy_returns)

# Analyze under different scenarios
scenario_analyzer = ScenarioAnalyzer(risk_free_rate=0.05)
scenarios = scenario_analyzer.analyze_all_scenarios(
    aapl_returns,
    market_returns=spy_returns,
    beta=beta
)

# Print results
print("Scenario Analysis - Apple Stock")
print("="*70)
for scenario_name, result in scenarios.items():
    print(f"\n{scenario_name}:")
    print(f"  Description: {result['description']}")
    for metric, values in result['metrics'].items():
        print(f"    {metric}: {values['base']:.4f} → {values['scenario']:.4f} (change: {values['pct_change']:.1f}%)")
```

### 4C. Sensitivity Analysis

```python
import yfinance as yf
from scenario_sensitivity_analysis import SensitivityAnalyzer
from metrics_calculator import MetricsCalculator

# Get data
aapl_prices = yf.download('AAPL', period='5y', progress=False)['Close']
spy_prices = yf.download('^GSPC', period='5y', progress=False)['Close']

# Calculate returns
calc = MetricsCalculator(risk_free_rate=0.05)
aapl_returns = calc.calculate_returns(aapl_prices)
spy_returns = calc.calculate_returns(spy_prices)

# Sensitivity analysis
sensitivity = SensitivityAnalyzer(risk_free_rate=0.05)

# How does Sharpe ratio change with interest rates?
print("Interest Rate Sensitivity:")
ir_sensitivity = sensitivity.interest_rate_sensitivity(aapl_returns, aapl_prices)
print(ir_sensitivity[['rate_change', 'sharpe_ratio', 'sharpe_change']])

# How does it change with volatility?
print("\nVolatility Sensitivity:")
vol_sensitivity = sensitivity.volatility_sensitivity(aapl_returns)
print(vol_sensitivity[['vol_multiplier', 'sharpe_ratio', 'sharpe_change']])

# Beta sensitivity
print("\nBeta Sensitivity:")
beta = calc.calculate_beta(aapl_returns, spy_returns)
beta_sensitivity = sensitivity.beta_sensitivity(aapl_returns, spy_returns)
print(beta_sensitivity[['beta_multiplier', 'sharpe_ratio', 'sharpe_change']])
```

### 5. Generate Custom Report

```python
from data_fetcher import HistoricalDataFetcher
from timeframe_aggregator import TimeframeAggregator
from metrics_reporter import MetricsReporter
from instrument_universe import EQUITIES

# Fetch tech stocks only
fetcher = HistoricalDataFetcher(years=5)
tech_stocks = {name: ticker for name, ticker in list(EQUITIES.items())[:5]}
data = fetcher.fetch_multiple_instruments(tech_stocks)

# Get market
market = fetcher.fetch_instrument_data('^GSPC')

# Calculate metrics
agg = TimeframeAggregator()
all_metrics = []

for ticker, prices_df in data.items():
    name = tech_stocks.get(ticker, ticker)
    metrics = agg.calculate_all_timeframes(
        prices_df['Close'],
        market_prices=market['Close'],
        instrument_name=name
    )
    flat = agg.flatten_timeframe_metrics(metrics, name, ticker)
    all_metrics.append(flat)

# Generate report
reporter = MetricsReporter(output_dir='tech_analysis')
reporter.save_combined_metrics(all_metrics, 'tech_stocks')
```

### 6. Find Best Performers

```python
import pandas as pd

# Load combined report
df = pd.read_csv('metrics_reports/combined_reports/portfolio_analysis_combined_*.csv')

# Best Sharpe ratios (annual)
best_sharpe = df.nlargest(5, 'sharpe_ratio_annual')[['instrument_name', 'sharpe_ratio_annual']]
print("Top 5 by Sharpe Ratio:")
print(best_sharpe)

# Lowest volatility
lowest_vol = df.nsmallest(5, 'volatility_annual')[['instrument_name', 'volatility_annual']]
print("\nLowest Volatility:")
print(lowest_vol)

# Highest CAGR
best_returns = df.nlargest(5, 'cagr_annual')[['instrument_name', 'cagr_annual']]
print("\nBest Returns (CAGR):")
print(best_returns)
```

### 7. Batch Update All Instruments

```python
python controlportfolio01.py  # Full analysis on all instruments
```

Or with options:
```bash
# Run with different parameters
python controlportfolio01.py --years 3 --rfr 0.06
```

---

## Key Metrics Explained

| Metric | Formula | Interpretation |
|--------|---------|-----------------|
| **CAGR** | (Ending Value / Starting Value)^(1/years) - 1 | Annualized return |
| **Sharpe Ratio** | (Return - Risk-Free Rate) / Volatility | Risk-adjusted return |
| **Sortino Ratio** | (Return - Risk-Free Rate) / Downside Dev | Penalizes downside only |
| **Max Drawdown** | Lowest Point / Previous Peak | Worst decline from peak |
| **Beta** | Cov(Asset, Market) / Var(Market) | Systematic risk (vs market) |
| **Alpha** | Actual Return - Expected Return (CAPM) | Excess return |
| **Volatility** | Std Dev of Returns | Price fluctuation magnitude |
| **Sharpe Ratio > 1** | ✅ Good | High risk-adjusted returns |
| **Sortino Ratio > 1** | ✅ Good | Good upside with limited downside |
| **Max Drawdown > -30%** | ⚠️ Risky | Large potential losses |
| **Beta > 1** | 📈 Aggressive | More volatile than market |
| **Beta < 1** | 📉 Defensive | Less volatile than market |

---

## File Structure Created

```
Your Project/
├── instrument_universe.py          # Define assets
├── data_fetcher.py                 # Fetch from Yahoo Finance
├── metrics_calculator.py            # Calculate metrics
├── capm_analyzer.py                # CAPM regression
├── timeframe_aggregator.py         # Multi-timeframe aggregation
├── scenario_sensitivity_analysis.py # Scenario & sensitivity analysis
├── metrics_reporter.py             # Generate reports
├── controlportfolio01.py           # Main script
│
├── historical_data/                 # Downloaded prices
├── metrics_reports/                 # Generated reports
│   ├── individual_instruments/      # Per-asset CSVs
│   └── combined_reports/            # Summary CSVs
│
└── portfolio_analysis.log           # Execution log
```

---

## Typical Analysis Timeline

| Action | Time |
|--------|------|
| Fetch 20 instruments | 2-3 min |
| Calculate metrics for 20 instruments | 1-2 min |
| Generate reports | 30 sec |
| **TOTAL** | **~5 min** |

For full analysis (100+ instruments): ~30-45 minutes

---

## Tips & Tricks

### Speed Up Testing
```bash
# Test with just 5 instruments
python controlportfolio01.py --sample 5
```

### Use Shorter Periods
```bash
# Quick analysis with 1 year of data
python controlportfolio01.py --years 1 --sample 10
```

### Adjust Risk-Free Rate
```bash
# Use 7% risk-free rate (for higher rates)
python controlportfolio01.py --rfr 0.07
```

### Skip Re-fetching Data
```bash
# After first run, reuse saved data
python controlportfolio01.py --skip-fetch
```

### Filter Large Results
```python
import pandas as pd

df = pd.read_csv('combined_metrics.csv')

# Only stocks with >1.0 Sharpe ratio
high_sharpe = df[df['sharpe_ratio_annual'] > 1.0]

# Only instruments with <15% volatility
low_vol = df[df['volatility_annual'] < 0.15]

# Export filtered results
low_vol.to_csv('filtered_results.csv', index=False)
```

---

## Troubleshooting

### "No data for instrument"
→ Check ticker symbol is correct on Yahoo Finance

### "Insufficient data for calculation"
→ Some instruments are too new or delisted
→ System gracefully skips these

### "Memory error"
→ Reduce sample size: `--sample 30`
→ Reduce years: `--years 2`

### "Rate limit exceeded"
→ Yahoo Finance has limits
→ Wait a few minutes and retry
→ Use `--skip-fetch` if data already downloaded

---

## Next Steps

1. ✅ Run: `python controlportfolio01.py --sample 20`
2. ✅ Review: Check `metrics_reports/combined_reports/`
3. ✅ Customize: Edit `instrument_universe.py` with your assets
4. ✅ Analyze: Use scripts above for custom analysis
5. ✅ Automate: Schedule with cron (Linux) or Task Scheduler (Windows)

---

## Support

All detailed information in `README.md`

Check `portfolio_analysis.log` for execution details and errors.
