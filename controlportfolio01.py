"""
MAIN ORCHESTRATION SCRIPT - Comprehensive Financial Analysis System
Coordinates data fetching, metrics calculation, CAPM analysis, and report generation
for a comprehensive portfolio of tradeable instruments
"""

import pandas as pd
import numpy as np
from datetime import datetime
import logging
import time
from pathlib import Path
import os

from instrument_universe import (
    get_all_instruments, 
    get_instruments_by_category,
    INSTRUMENT_UNIVERSE
)
from data_fetcher import HistoricalDataFetcher
from metrics_calculator import MetricsCalculator
from timeframe_aggregator import TimeframeAggregator, create_metric_summary_for_export
from metrics_reporter import MetricsReporter
from scenario_sensitivity_analysis import ScenarioAnalyzer, SensitivityAnalyzer

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('portfolio_analysis.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class ComprehensivePortfolioAnalyzer:
    """Main orchestrator for comprehensive portfolio analysis."""
    
    def __init__(self, data_years=5, risk_free_rate=0.05):
        """
        Initialize analyzer.
        
        Args:
            data_years: Years of historical data to analyze
            risk_free_rate: Risk-free rate for calculations (fallback if no T-Bill data)
        """
        self.data_years = data_years
        self.risk_free_rate = risk_free_rate
        
        # Initialize components
        self.fetcher = HistoricalDataFetcher(years=data_years)
        self.calculator = MetricsCalculator(risk_free_rate=risk_free_rate)
        self.aggregator = TimeframeAggregator(risk_free_rate=risk_free_rate)
        self.reporter = MetricsReporter()
        self.scenario_analyzer = ScenarioAnalyzer(risk_free_rate=risk_free_rate)
        self.sensitivity_analyzer = SensitivityAnalyzer(risk_free_rate=risk_free_rate)
        
        # Data storage
        self.instrument_data = {}
        self.market_indices_data = {}
        self.risk_free_rate_data = {}
        self.daily_risk_free_rates = None  # Will be populated from T-Bill data
        self.all_metrics = []
        self.scenario_results = {}  # Store scenario analysis results
        self.sensitivity_results = {}  # Store sensitivity analysis results
        
        logger.info(f"Analyzer initialized - {data_years} years, {risk_free_rate*100}% RFR (fallback)")
        logger.info("Will use historical T-Bill yields if available")
    
    def fetch_all_data(self, sample_size=None):
        """
        Fetch historical data for all instruments.
        
        Args:
            sample_size: Limit number of instruments for testing (optional)
        """
        logger.info("="*70)
        logger.info("PHASE 1: FETCHING HISTORICAL DATA")
        logger.info("="*70)
        
        all_instruments = get_all_instruments()
        
        if sample_size:
            all_instruments = dict(list(all_instruments.items())[:sample_size])
            logger.info(f"Fetching SAMPLE of {sample_size} instruments")
        else:
            logger.info(f"Fetching ALL {len(all_instruments)} instruments")
        
        # Fetch instruments
        self.instrument_data = self.fetcher.fetch_multiple_instruments(all_instruments)
        self.fetcher.save_all_instruments(self.instrument_data)
        
        # Fetch market indices separately for benchmark
        logger.info("\nFetching market indices...")
        indices = get_instruments_by_category('indices')
        self.market_indices_data = self.fetcher.fetch_multiple_instruments(indices)
        
        # Fetch risk-free rate
        logger.info("\nFetching risk-free rate data...")
        rfr = get_instruments_by_category('risk_free_rate')
        self.risk_free_rate_data = self.fetcher.fetch_multiple_instruments(rfr)
        
        # Extract daily risk-free rates from T-Bill data
        # T-Bill ticker is '^IRX' - Close price is annualized yield
        if '^IRX' in self.risk_free_rate_data:
            tbill_df = self.risk_free_rate_data['^IRX']
            # Close prices are annualized percentages, convert to decimal
            self.daily_risk_free_rates = tbill_df['Close'] / 100
            logger.info(f"✓ Using {len(self.daily_risk_free_rates)} daily T-Bill yields as risk-free rates")
            logger.info(f"  Average yield: {self.daily_risk_free_rates.mean()*100:.2f}%")
        else:
            logger.warning("T-Bill data not found - will use constant risk-free rate assumption")
        
        logger.info(f"✓ Data fetch complete: {len(self.instrument_data)} instruments")
    
    def calculate_instrument_metrics(self, instrument_name, ticker, prices_df, 
                                    market_benchmark=None):
        """
        Calculate all metrics for a single instrument.
        
        Args:
            instrument_name: Human-readable name
            ticker: Ticker symbol
            prices_df: DataFrame with OHLCV data
            market_benchmark: Market index prices for CAPM (optional)
        
        Returns:
            Dictionary with flattened metrics or None if calculation fails
        """
        try:
            prices = prices_df['Close']
            
            # Get market prices for beta/alpha calculation
            market_prices = None
            if market_benchmark is not None:
                market_prices = market_benchmark['Close']
            
            # Create aggregator with actual T-Bill yields if available
            if self.daily_risk_free_rates is not None:
                aggregator = TimeframeAggregator(
                    risk_free_rate=self.risk_free_rate,
                    daily_risk_free_rates=self.daily_risk_free_rates
                )
            else:
                aggregator = TimeframeAggregator(risk_free_rate=self.risk_free_rate)
            
            # Calculate metrics at all timeframes
            all_timeframes = aggregator.calculate_all_timeframes(
                prices,
                market_prices=market_prices,
                instrument_name=instrument_name
            )
            
            if not all_timeframes:
                logger.warning(f"No metrics calculated for {instrument_name}")
                return None
            
            # Flatten metrics for CSV export
            flattened = aggregator.flatten_timeframe_metrics(
                all_timeframes,
                instrument_name=instrument_name,
                ticker=ticker
            )
            
            return flattened
        
        except Exception as e:
            logger.error(f"Error calculating metrics for {instrument_name}: {str(e)}")
            return None
    
    def analyze_all_instruments(self):
        """
        Calculate metrics for all fetched instruments.
        """
        logger.info("="*70)
        logger.info("PHASE 2: CALCULATING FINANCIAL METRICS")
        logger.info("="*70)
        
        if not self.instrument_data:
            logger.error("No instrument data available. Run fetch_all_data() first.")
            return
        
        # Get primary market index for benchmarking (S&P 500)
        market_benchmark = None
        for ticker, df in self.market_indices_data.items():
            if '^GSPC' in ticker or 'S&P' in str(df.get('Name', '')):
                market_benchmark = df
                logger.info(f"Using {df.get('Name', ticker)} as market benchmark")
                break
        
        total = len(self.instrument_data)
        
        for idx, (ticker, prices_df) in enumerate(self.instrument_data.items(), 1):
            # Get instrument name
            name = prices_df['Name'].iloc[0] if 'Name' in prices_df.columns else ticker
            
            logger.info(f"\n[{idx}/{total}] Analyzing {name} ({ticker})...")
            
            # Calculate metrics
            metrics = self.calculate_instrument_metrics(
                name,
                ticker,
                prices_df,
                market_benchmark=market_benchmark
            )
            
            if metrics:
                self.all_metrics.append(metrics)
                
                # Save individual metrics CSV
                self.reporter.save_instrument_metrics(name, ticker, metrics)
        
        logger.info(f"\n✓ Metrics calculated for {len(self.all_metrics)} instruments")
    
    def perform_scenario_analysis(self):
        """
        Perform scenario analysis for all instruments.
        """
        logger.info("="*70)
        logger.info("PHASE 2B: SCENARIO ANALYSIS")
        logger.info("="*70)
        
        if not self.instrument_data:
            logger.warning("No instrument data available for scenario analysis")
            return
        
        # Get market benchmark for beta
        market_benchmark = None
        for ticker, df in self.market_indices_data.items():
            if '^GSPC' in ticker:
                market_benchmark = df
                break
        
        scenario_summary_data = []
        
        for ticker, prices_df in list(self.instrument_data.items())[:10]:  # Sample for speed
            try:
                name = prices_df['Name'].iloc[0] if 'Name' in prices_df.columns else ticker
                prices = prices_df['Close']
                returns = self.calculator.calculate_returns(prices)
                
                # Calculate beta if market data available
                beta = None
                if market_benchmark is not None:
                    market_returns = self.calculator.calculate_returns(market_benchmark['Close'])
                    beta = self.calculator.calculate_beta(returns, market_returns)
                
                # Run scenario analysis
                scenarios = self.scenario_analyzer.analyze_all_scenarios(
                    returns,
                    market_returns=market_benchmark['Close'] if market_benchmark else None,
                    beta=beta
                )
                
                self.scenario_results[ticker] = scenarios
                
                # Create summary row
                for scenario_name, result in scenarios.items():
                    row = {
                        'instrument': name,
                        'ticker': ticker,
                        'scenario': scenario_name,
                    }
                    
                    for metric_name, values in result['metrics'].items():
                        row[f'{metric_name}_base'] = values['base']
                        row[f'{metric_name}_scenario'] = values['scenario']
                        row[f'{metric_name}_change'] = values['change']
                        row[f'{metric_name}_pct_change'] = values['pct_change']
                    
                    scenario_summary_data.append(row)
                
                logger.info(f"✓ Scenario analysis completed for {name}")
            
            except Exception as e:
                logger.warning(f"Scenario analysis failed for {ticker}: {str(e)}")
        
        # Save scenario analysis results
        if scenario_summary_data:
            scenario_df = pd.DataFrame(scenario_summary_data)
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = os.path.join(
                self.reporter.combined_dir,
                f"scenario_analysis_{timestamp}.csv"
            )
            scenario_df.to_csv(filename, index=False)
            logger.info(f"✓ Scenario analysis saved to {filename}")
    
    def perform_sensitivity_analysis(self):
        """
        Perform sensitivity analysis for all instruments.
        """
        logger.info("="*70)
        logger.info("PHASE 2C: SENSITIVITY ANALYSIS")
        logger.info("="*70)
        
        if not self.instrument_data:
            logger.warning("No instrument data available for sensitivity analysis")
            return
        
        # Get market benchmark
        market_benchmark = None
        for ticker, df in self.market_indices_data.items():
            if '^GSPC' in ticker:
                market_benchmark = df
                break
        
        sensitivity_summary_data = []
        
        for ticker, prices_df in list(self.instrument_data.items())[:5]:  # Sample for speed
            try:
                name = prices_df['Name'].iloc[0] if 'Name' in prices_df.columns else ticker
                prices = prices_df['Close']
                returns = self.calculator.calculate_returns(prices)
                
                # Interest rate sensitivity
                ir_sensitivity = self.sensitivity_analyzer.interest_rate_sensitivity(returns, prices)
                
                # Volatility sensitivity
                vol_sensitivity = self.sensitivity_analyzer.volatility_sensitivity(returns)
                
                self.sensitivity_results[ticker] = {
                    'interest_rate': ir_sensitivity,
                    'volatility': vol_sensitivity
                }
                
                # Save individual sensitivity results
                for sensitivity_type, df in self.sensitivity_results[ticker].items():
                    safe_name = name.replace(' ', '_').replace('/', '_').lower()
                    filename = os.path.join(
                        self.reporter.individual_dir,
                        f"{safe_name}_{ticker}_sensitivity_{sensitivity_type}.csv"
                    )
                    df.to_csv(filename, index=False)
                
                logger.info(f"✓ Sensitivity analysis completed for {name}")
            
            except Exception as e:
                logger.warning(f"Sensitivity analysis failed for {ticker}: {str(e)}")
    
    def generate_reports(self):
        """
        Generate comprehensive reports and summaries.
        """
        logger.info("="*70)
        logger.info("PHASE 3: GENERATING REPORTS")
        logger.info("="*70)
        
        if not self.all_metrics:
            logger.error("No metrics available. Run analyze_all_instruments() first.")
            return
        
        # Build categories mapping
        categories_dict = {}
        for category, instruments in INSTRUMENT_UNIVERSE.items():
            if category in ['indices', 'risk_free_rate']:
                continue
            for name, ticker in instruments.items():
                categories_dict[ticker] = category
        
        # Generate full report suite
        report_files = self.reporter.generate_full_report(
            self.all_metrics,
            categories_dict=categories_dict,
            report_prefix='portfolio_analysis'
        )
        
        # Print instrument rankings by key metrics
        self.print_rankings()
        
        return report_files
    
    def print_rankings(self):
        """
        Print top/bottom performers for key metrics.
        """
        df = pd.DataFrame(self.all_metrics)
        
        key_metrics = [
            'sharpe_ratio_annual',
            'cagr_annual',
            'max_drawdown_annual',
            'volatility_annual',
        ]
        
        print("\n" + "="*70)
        print("KEY PERFORMANCE RANKINGS")
        print("="*70)
        
        for metric in key_metrics:
            if metric in df.columns:
                print(f"\n{metric.upper().replace('_', ' ')}")
                print("-"*70)
                
                # Top 5
                valid_data = df[['instrument_name', metric]].dropna()
                
                if metric == 'max_drawdown_annual':
                    # For drawdown, highest (closest to 0) is best
                    top = valid_data.nlargest(5, metric)
                else:
                    top = valid_data.nlargest(5, metric)
                
                for idx, (_, row) in enumerate(top.iterrows(), 1):
                    print(f"  {idx}. {row['instrument_name']:<40} {row[metric]:>10.4f}")
    
    def run_full_analysis(self, sample_size=None, skip_fetch=False):
        """
        Run complete analysis pipeline.
        
        Args:
            sample_size: Limit instruments for testing
            skip_fetch: Skip data fetching (use previously saved data)
        """
        start_time = datetime.now()
        
        print("\n" + "="*70)
        print("COMPREHENSIVE PORTFOLIO ANALYSIS")
        print("="*70)
        print(f"Start Time: {start_time.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"Risk-Free Rate Assumption: {self.risk_free_rate*100}% (fallback)")
        print(f"Will use historical US 3-Month T-Bill yields when available")
        print(f"Data Period: {self.data_years} years")
        print("="*70 + "\n")
        
        try:
            # Phase 1: Fetch data
            if not skip_fetch:
                self.fetch_all_data(sample_size=sample_size)
            else:
                logger.info("Skipping data fetch - using previously saved data")
            
            # Phase 2: Calculate metrics
            self.analyze_all_instruments()
            
            # Phase 2B: Scenario analysis
            self.perform_scenario_analysis()
            
            # Phase 2C: Sensitivity analysis
            self.perform_sensitivity_analysis()
            
            # Phase 3: Generate reports
            self.generate_reports()
            
            # Summary
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds() / 60
            
            print("\n" + "="*70)
            print("ANALYSIS COMPLETE")
            print("="*70)
            print(f"End Time: {end_time.strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"Duration: {duration:.1f} minutes")
            print(f"Instruments Analyzed: {len(self.all_metrics)}")
            print(f"Output Directory: {self.reporter.output_dir}")
            print("="*70 + "\n")
            
        except Exception as e:
            logger.error(f"Analysis failed: {str(e)}", exc_info=True)
            raise

def main():
    """
    Main entry point.
    """
    import argparse
    
    parser = argparse.ArgumentParser(description='Comprehensive Portfolio Analysis')
    parser.add_argument('--years', type=int, default=5, help='Years of historical data')
    parser.add_argument('--sample', type=int, default=None, help='Sample size for testing')
    parser.add_argument('--skip-fetch', action='store_true', help='Skip data fetching')
    parser.add_argument('--rfr', type=float, default=0.05, help='Risk-free rate')
    
    args = parser.parse_args()
    
    # Create analyzer
    analyzer = ComprehensivePortfolioAnalyzer(
        data_years=args.years,
        risk_free_rate=args.rfr
    )
    
    # Run analysis
    analyzer.run_full_analysis(
        sample_size=args.sample,
        skip_fetch=args.skip_fetch
    )

if __name__ == "__main__":
    main()
