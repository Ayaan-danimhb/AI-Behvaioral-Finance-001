# Comprehensive Financial Analysis System

A complete Python-based system for analyzing tradeable financial instruments (stocks, ETFs, bonds, REITs, commodities) with advanced metrics calculation, CAPM analysis, and multi-timeframe reporting.

## Overview

This system provides a unified workflow for:
1. **Data Collection**: Historical data for 5+ years across diversified asset classes
2. **Metrics Calculation**: 15+ financial metrics per instrument
3. **Multi-Timeframe Analysis**: Daily, Weekly, Monthly, Quarterly, Semi-Annual, Annual
4. **CAPM Analysis**: Beta, Alpha, and regression statistics
5. **Comprehensive Reporting**: Individual and combined CSV exports

## Project Structure

```
AI_Behavioral_Finance_001/
├── instrument_universe.py          # Define tradeable instruments
├── data_fetcher.py                 # Fetch historical data from Yahoo Finance
├── metrics_calculator.py            # Calculate individual metrics
├── capm_analyzer.py                # CAPM regression analysis
├── timeframe_aggregator.py         # Multi-timeframe metric aggregation
├── scenario_sensitivity_analysis.py # Scenario & sensitivity analysis
├── metrics_reporter.py             # CSV export and reporting
├── controlportfolio01.py           # Main orchestration script
│
├── historical_data/                # Fetched OHLCV data (auto-created)
├── metrics_reports/                # Generated reports (auto-created)
│   ├── individual_instruments/
│   └── combined_reports/
│
└── market_data/                    # Market indices data
    ├── s&p_500.csv
    ├── dow_jones_industrial_average.csv
    ├── nasdaq_composite.csv
    ├── russell_2000.csv
    └── us_3-month_t-bill.csv
```

## Instruments Covered

### Equities (Stocks)
- Tech: AAPL, MSFT, GOOGL, AMZN, TSLA, NVDA, META, BRK.B
- Financials: JPM, BAC, GS
- Healthcare: JNJ, PFE, UNH
- Mid-cap & Small-cap: CRWD, DDOG, SHOP, ZM

### ETFs
- Broad market: VOO, IVV, SPY, QQQ, QQQM
- Sectors: XLK (Tech), XLF (Finance), XLV (Healthcare), XLY (Consumer), XLI (Industrial)
- Bonds: AGG, BND, IEF, LQD, HYG, TIP
- International: VEA, EFA
- REITs: VNQ, IYR, O, DLR, CCI, PLD
- Commodities: GLD, USO, DBC

### Bonds & Fixed Income
- Treasury notes and bonds (various maturities)
- Corporate bonds (Investment grade & High yield)
- TIPS (Inflation-protected)

### Market Indices
- S&P 500, Dow Jones, NASDAQ Composite, Russell 2000
- US 3-Month T-Bill (risk-free rate proxy)

## Calculated Metrics

### Per-Instrument Metrics
1. **Return Metrics**
   - Total Return
   - CAGR (Compound Annual Growth Rate)
   - Implied Growth Rate
   - Daily Mean Return

2. **Risk Metrics**
   - Volatility (Annualized)
   - Max Drawdown
   - Value at Risk (VaR) 95%
   - Conditional Value at Risk (CVaR/Expected Shortfall) 95%
   - Daily Std Dev
   - Skewness & Kurtosis

3. **Risk-Adjusted Return Metrics**
   - Sharpe Ratio
   - Sortino Ratio (downside deviation)

4. **CAPM & Benchmarking Metrics**
   - Beta (systematic risk)
   - Alpha (excess return)
   - Information Ratio (vs benchmark)

### Timeframes
All metrics calculated at:
- **Daily**
- **Weekly**
- **Monthly**
- **Quarterly**
- **Semi-Annual**
- **Annual**

## Scenario & Sensitivity Analysis

### Scenario Analysis
Analyze instrument performance under different market conditions:

**Predefined Scenarios:**
- **Bull Market**: +20% return boost, -10% volatility reduction
- **Base Case**: Normal market conditions (no shocks)
- **Bear Market**: -25% return, +30% volatility increase
- **Crisis**: -50% return, +80% volatility increase, market crash dynamics
- **Stagflation**: -15% return, +50% volatility (high inflation + low growth)
- **Deflationary**: +10% return, -20% volatility (falling prices and rates)

Each scenario shows:
- Base case metrics (current)
- Scenario metrics (what-if)
- Absolute change in metrics
- Percentage change in metrics

**Output:** `scenario_analysis_TIMESTAMP.csv`

### Sensitivity Analysis
Analyze how metrics respond to changes in key parameters:

**Parameters Analyzed:**
- **Interest Rate Sensitivity**: How metrics change with +/- 2% interest rate moves
- **Volatility Sensitivity**: Impact of volatility changing 50% to 200% of current
- **Beta Sensitivity**: Systematic risk changes 50% to 200% of current beta

**Output Files:**
- `{instrument}_sensitivity_interest_rate.csv`
- `{instrument}_sensitivity_volatility.csv`
- One-way and two-way sensitivity tables
- Tornado charts showing parameter impact ranking

## Quick Start

### Installation

1. Install required Python packages:
```bash
pip install yfinance pandas numpy scipy
```

2. Navigate to project directory:
```bash
cd c:\Users\danim\Documents\AI_Behavioral_Finance_001
```

### Basic Usage

#### Run Complete Analysis (All Instruments)
```bash
python controlportfolio01.py
```

#### Run with Options
```bash
# Analyze only 10 instruments (for testing)
python controlportfolio01.py --sample 10

# Use custom risk-free rate (7%)
python controlportfolio01.py --rfr 0.07

# Use 3 years of data instead of 5
python controlportfolio01.py --years 3

# Skip data fetching (use previously saved data)
python controlportfolio01.py --skip-fetch
```

### Individual Module Usage

#### 1. Fetch Historical Data
```python
from data_fetcher import HistoricalDataFetcher
from instrument_universe import get_all_instruments

fetcher = HistoricalDataFetcher(years=5)
instruments = get_all_instruments()
data = fetcher.fetch_multiple_instruments(instruments)
fetcher.save_all_instruments(data)
```

#### 2. Calculate Metrics
```python
from metrics_calculator import MetricsCalculator
import yfinance as yf

calc = MetricsCalculator(risk_free_rate=0.05)
prices = yf.download('AAPL', period='5y')['Close']
market = yf.download('^GSPC', period='5y')['Close']

metrics = calc.calculate_all_metrics(prices, market_prices=market, years=5)
```

#### 3. Multi-Timeframe Analysis
```python
from timeframe_aggregator import TimeframeAggregator
import yfinance as yf

aggregator = TimeframeAggregator()
prices = yf.download('AAPL', period='5y')['Close']
market = yf.download('^GSPC', period='5y')['Close']

all_metrics = aggregator.calculate_all_timeframes(
    prices, 
    market_prices=market,
    instrument_name='Apple'
)
```

#### 4. CAPM Analysis
```python
from capm_analyzer import CAPMAnalyzer
import yfinance as yf

analyzer = CAPMAnalyzer(risk_free_rate=0.05)
asset_returns = analyzer.calculate_returns(yf.download('AAPL', period='5y')['Close'])
market_returns = analyzer.calculate_returns(yf.download('^GSPC', period='5y')['Close'])

capm = analyzer.run_capm_regression(asset_returns, market_returns)
```

#### 5. Generate Reports
```python
from metrics_reporter import MetricsReporter

reporter = MetricsReporter(output_dir='my_reports')
reporter.generate_full_report(
    all_metrics_list,
    categories_dict={'AAPL': 'equities', 'VOO': 'etfs'}
)
```

## Output Files

### Individual Instrument CSVs
Located in: `metrics_reports/individual_instruments/`

Format: `{instrument_name}_{ticker}.csv`

Columns include all metrics at each timeframe:
- `sharpe_ratio_daily`, `sharpe_ratio_weekly`, ... `sharpe_ratio_annual`
- `max_drawdown_daily`, `max_drawdown_weekly`, ... `max_drawdown_annual`
- `volatility_daily`, `volatility_weekly`, ... `volatility_annual`
- Plus all other calculated metrics

### Combined Report CSV
Located in: `metrics_reports/combined_reports/`

File: `portfolio_analysis_combined_{timestamp}.csv`

Rows: One row per instrument
Columns: All metrics at all timeframes

### Category Summaries
Separate CSVs for each asset category:
- `category_equities.csv`
- `category_etfs.csv`
- `category_bonds.csv`
- `category_reits.csv`
- etc.

### Summary Statistics
File: `portfolio_analysis_statistics_{timestamp}.csv`

Statistical summary across all instruments:
- Mean, Median, Std Dev
- Min, Max, Count
- For each metric at each timeframe

## Customization

### Add New Instruments

Edit `instrument_universe.py`:

```python
EQUITIES = {
    'My New Stock': 'NEWT',  # Add here
    ...
}
```

### Change Risk-Free Rate

```python
analyzer = ComprehensivePortfolioAnalyzer(risk_free_rate=0.06)
```

### Modify Timeframes

Edit in `timeframe_aggregator.py`:

```python
TIMEFRAMES = {
    'daily': '1D',
    'weekly': 'W',
    # Add or remove timeframes here
}
```

### Custom Metrics

Add methods to `MetricsCalculator`:

```python
@staticmethod
def my_custom_metric(returns):
    """Calculate custom metric."""
    return some_calculation(returns)
```

## Performance Considerations

- **Data Fetching**: Takes longer on first run (~2-5 min for ~150 instruments)
- **Calculations**: Depends on number of instruments and data points
- **Memory**: Recommend 4GB+ RAM for full dataset

For testing, use `--sample 10` to run on subset of instruments.

## Logging

Analysis logs are saved to `portfolio_analysis.log`. Check this file for:
- Data fetch status
- Calculation warnings/errors
- Report generation details

## Troubleshooting

### No data returned for instrument
- Check internet connection
- Verify ticker symbol is correct
- Try again later (Yahoo Finance rate limits)

### Insufficient data for metrics
- Some instruments may have < 5 years of history
- The system gracefully skips these
- Check `portfolio_analysis.log` for details

### Memory errors
- Reduce sample size: `--sample 50`
- Reduce years: `--years 2`
- Run on fewer instruments at a time

## Example Analysis Workflow

```python
# 1. Full analysis pipeline
python controlportfolio01.py --sample 20

# 2. Review results
# Check metrics_reports/combined_reports/ for CSVs

# 3. Custom analysis of specific sector
from data_fetcher import HistoricalDataFetcher
from instrument_universe import get_instruments_by_category
from metrics_reporter import MetricsReporter

fetcher = HistoricalDataFetcher()
equities = get_instruments_by_category('equities')
data = fetcher.fetch_multiple_instruments(equities)
# ... calculate metrics ...
reporter = MetricsReporter()
reporter.generate_full_report(metrics_list)
```

## API Reference

### ComprehensivePortfolioAnalyzer
```python
analyzer = ComprehensivePortfolioAnalyzer(data_years=5, risk_free_rate=0.05)
analyzer.fetch_all_data(sample_size=None)
analyzer.analyze_all_instruments()
analyzer.generate_reports()
analyzer.run_full_analysis(sample_size=None, skip_fetch=False)
```

### MetricsCalculator
```python
calc = MetricsCalculator(risk_free_rate=0.05)
metrics = calc.calculate_all_metrics(prices, returns=None, market_prices=None, years=None)
```

### TimeframeAggregator
```python
agg = TimeframeAggregator(risk_free_rate=0.05)
all_metrics = agg.calculate_all_timeframes(prices, market_prices=None)
flattened = agg.flatten_timeframe_metrics(all_metrics, 'Apple', 'AAPL')
```

### CAPMAnalyzer
```python
capm = CAPMAnalyzer(risk_free_rate=0.05)
results = capm.run_capm_regression(asset_returns, market_returns)
```

### MetricsReporter
```python
reporter = MetricsReporter(output_dir='metrics_reports')
reporter.save_instrument_metrics('Apple', 'AAPL', metrics_dict)
report_files = reporter.generate_full_report(all_metrics, categories_dict)
```

### ScenarioAnalyzer
```python
from scenario_sensitivity_analysis import ScenarioAnalyzer

analyzer = ScenarioAnalyzer(risk_free_rate=0.05)
# Analyze single scenario
result = analyzer.analyze_scenario(returns, 'Bear Market', market_returns, beta)

# Analyze all scenarios
all_scenarios = analyzer.analyze_all_scenarios(returns, market_returns, beta)
summary_df = analyzer.create_scenario_summary_df(all_scenarios)
```

### SensitivityAnalyzer
```python
from scenario_sensitivity_analysis import SensitivityAnalyzer

analyzer = SensitivityAnalyzer(risk_free_rate=0.05)

# Interest rate sensitivity
ir_sensitivity = analyzer.interest_rate_sensitivity(returns, prices, rates_change_range=np.linspace(-0.02, 0.02, 9))

# Volatility sensitivity
vol_sensitivity = analyzer.volatility_sensitivity(returns, vol_change_range=np.linspace(0.5, 2.0, 9))

# Beta sensitivity
beta_sensitivity = analyzer.beta_sensitivity(returns, market_returns, beta_change_range=np.linspace(0.5, 2.0, 9))

# Two-way sensitivity table
table = analyzer.two_way_sensitivity_table(returns, 'interest_rate', [-0.02, -0.01, 0, 0.01, 0.02],
                                          'volatility', [0.8, 0.9, 1.0, 1.1, 1.2])
```

## Next Steps

1. **Run initial analysis**: `python controlportfolio01.py --sample 20`
2. **Review generated reports** in `metrics_reports/combined_reports/`
3. **Customize instrument universe** for your portfolio
4. **Schedule regular updates** (see cron/Task Scheduler setup)
5. **Build dashboard** to visualize metrics over time

## Support & Issues

Check `portfolio_analysis.log` for detailed error messages and diagnostic information.

## Version History

- v1.1 (Scenario & Sensitivity): Added scenario analysis (6 predefined scenarios) and sensitivity analysis (interest rate, volatility, beta)
- v1.0 (Initial): Full system with 7 modules, 15+ metrics, 6 timeframes
