"""
Multi-Timeframe Aggregator
Aggregates metrics at different time frequencies: daily, weekly, monthly, quarterly, semi-annual, annual
"""

import pandas as pd
import numpy as np
from metrics_calculator import MetricsCalculator
import logging

logger = logging.getLogger(__name__)

class TimeframeAggregator:
    """Aggregates financial metrics at multiple timeframes."""
    
    TIMEFRAMES = {
        'daily': '1D',
        'weekly': 'W',
        'monthly': 'M',
        'quarterly': 'Q',
        'semi-annual': '6M',
        'annual': 'Y',
    }
    
    def __init__(self, risk_free_rate=0.05, daily_risk_free_rates=None):
        """
        Initialize aggregator.
        
        Args:
            risk_free_rate: Annual risk-free rate
            daily_risk_free_rates: Series of daily risk-free rates (e.g., T-Bill yields)
        """
        self.calculator = MetricsCalculator(risk_free_rate, daily_risk_free_rates)
        self.daily_risk_free_rates = daily_risk_free_rates
    
    @staticmethod
    def resample_prices(prices, timeframe):
        """
        Resample price series to specified timeframe.
        Uses closing price at end of period.
        
        Args:
            prices: Daily price series
            timeframe: One of 'D', 'W', 'M', 'Q', '6M', 'Y'
        
        Returns:
            Resampled price series
        """
        if timeframe == '1D':
            return prices
        
        resampled = prices.resample(timeframe).last()
        return resampled.dropna()
    
    def calculate_metrics_for_timeframe(self, prices, timeframe, market_prices=None,
                                       instrument_name=''):
        """
        Calculate all metrics for a specific timeframe.
        
        Args:
            prices: Daily price series
            timeframe: One of the keys in TIMEFRAMES
            market_prices: Market benchmark prices (optional)
            instrument_name: Name for logging
        
        Returns:
            Dictionary with metrics for this timeframe
        """
        if timeframe not in self.TIMEFRAMES:
            raise ValueError(f"Invalid timeframe: {timeframe}")
        
        tf_key = self.TIMEFRAMES[timeframe]
        resampled_prices = self.resample_prices(prices, tf_key)
        
        if resampled_prices.empty or len(resampled_prices) < 2:
            logger.warning(f"Insufficient data for {timeframe} timeframe")
            return {}
        
        # Calculate number of years worth of periods
        if timeframe == 'daily':
            years = len(resampled_prices) / 252
        elif timeframe == 'weekly':
            years = len(resampled_prices) / 52
        elif timeframe == 'monthly':
            years = len(resampled_prices) / 12
        elif timeframe == 'quarterly':
            years = len(resampled_prices) / 4
        elif timeframe == 'semi-annual':
            years = len(resampled_prices) / 2
        else:  # annual
            years = len(resampled_prices)
        
        # Resample market prices if provided
        market_resampled = None
        if market_prices is not None:
            market_resampled = self.resample_prices(market_prices, tf_key)
        
        # Resample risk-free rates if provided
        rfr_resampled = None
        if self.daily_risk_free_rates is not None:
            rfr_resampled = self.resample_prices(self.daily_risk_free_rates, tf_key)
        
        # Create calculator with resampled risk-free rates
        calc = MetricsCalculator(
            risk_free_rate=self.calculator.risk_free_rate,
            daily_risk_free_rates=rfr_resampled
        )
        
        metrics = calc.calculate_all_metrics(
            resampled_prices,
            market_prices=market_resampled,
            years=max(years, 1),  # Ensure at least 1 year
            instrument_name=f"{instrument_name} ({timeframe})"
        )
        
        metrics['num_periods'] = len(resampled_prices)
        metrics['timeframe'] = timeframe
        
        return metrics
    
    def calculate_all_timeframes(self, prices, market_prices=None, instrument_name=''):
        """
        Calculate metrics for all timeframes.
        
        Args:
            prices: Daily price series
            market_prices: Market benchmark prices (optional)
            instrument_name: Name for logging
        
        Returns:
            Dictionary: {timeframe: {metrics}, ...}
        """
        all_metrics = {}
        
        for timeframe in self.TIMEFRAMES.keys():
            logger.info(f"Calculating {timeframe} metrics for {instrument_name}")
            metrics = self.calculate_metrics_for_timeframe(
                prices,
                timeframe,
                market_prices=market_prices,
                instrument_name=instrument_name
            )
            
            if metrics:
                all_metrics[timeframe] = metrics
        
        return all_metrics
    
    @staticmethod
    def flatten_timeframe_metrics(all_timeframes_metrics, instrument_name='', ticker=''):
        """
        Flatten multi-timeframe metrics into a single row for CSV export.
        
        Args:
            all_timeframes_metrics: Output from calculate_all_timeframes()
            instrument_name: Human-readable name
            ticker: Ticker symbol
        
        Returns:
            Dictionary with flattened metrics (one row)
        """
        row = {
            'instrument_name': instrument_name,
            'ticker': ticker,
        }
        
        # Add metrics for each timeframe
        for timeframe, metrics in all_timeframes_metrics.items():
            for metric_name, value in metrics.items():
                # Skip non-numeric or special columns
                if metric_name in ['timeframe', 'instrument_name']:
                    continue
                
                # Create column name: metric_name_timeframe
                col_name = f"{metric_name}_{timeframe}"
                row[col_name] = value
        
        return row
    
    @staticmethod
    def create_summary_report(all_instruments_data):
        """
        Create a summary report from all instruments' metrics.
        
        Args:
            all_instruments_data: List of dictionaries from flatten_timeframe_metrics()
        
        Returns:
            DataFrame with all instruments and their metrics
        """
        df = pd.DataFrame(all_instruments_data)
        
        # Sort by instrument name
        df = df.sort_values('instrument_name').reset_index(drop=True)
        
        return df
    
    @staticmethod
    def group_metrics_by_category(summary_df, categories):
        """
        Group metrics by category (e.g., all tech stocks, all ETFs, etc.).
        
        Args:
            summary_df: Summary report DataFrame
            categories: Dictionary mapping ticker to category
        
        Returns:
            DataFrame with category column
        """
        summary_df['category'] = summary_df['ticker'].map(categories)
        return summary_df

def create_metric_summary_for_export(all_timeframes_metrics):
    """
    Create a detailed summary suitable for CSV export.
    Includes all metrics organized by timeframe.
    
    Args:
        all_timeframes_metrics: Dictionary from calculate_all_timeframes()
    
    Returns:
        Dictionary with organized metrics
    """
    summary = {}
    
    for timeframe, metrics in all_timeframes_metrics.items():
        for metric_name, value in metrics.items():
            key = f"{metric_name}_{timeframe}"
            if isinstance(value, float):
                summary[key] = round(value, 6) if abs(value) < 1 else round(value, 4)
            else:
                summary[key] = value
    
    return summary

if __name__ == "__main__":
    # Test aggregator
    import yfinance as yf
    
    aggregator = TimeframeAggregator(risk_free_rate=0.05)
    
    # Test with Apple
    aapl_prices = yf.download('AAPL', period='5y', progress=False)['Close']
    spy_prices = yf.download('^GSPC', period='5y', progress=False)['Close']
    
    print("Calculating metrics for Apple at multiple timeframes...")
    all_metrics = aggregator.calculate_all_timeframes(
        aapl_prices,
        market_prices=spy_prices,
        instrument_name='Apple'
    )
    
    print("\nTimeframes calculated:")
    for timeframe, metrics in all_metrics.items():
        print(f"\n{timeframe}:")
        print(f"  Periods: {metrics.get('num_periods', 'N/A')}")
        print(f"  Sharpe Ratio: {metrics.get('sharpe_ratio', 'N/A'):.4f}")
        print(f"  Max Drawdown: {metrics.get('max_drawdown', 'N/A'):.4f}")
