"""
Financial Metrics Calculator
Calculates comprehensive financial metrics for instruments and indices
"""

import numpy as np
import pandas as pd
from scipy.stats import norm
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class MetricsCalculator:
    """Calculates financial metrics from price/return data."""
    
    def __init__(self, risk_free_rate=0.05, daily_risk_free_rates=None):
        """
        Initialize calculator.
        
        Args:
            risk_free_rate: Annual risk-free rate (default 5%) - used if daily_risk_free_rates not provided
            daily_risk_free_rates: Series of daily risk-free rates (e.g., T-Bill yields), optional
        """
        self.risk_free_rate = risk_free_rate
        self.daily_risk_free_rates = daily_risk_free_rates
    
    @staticmethod
    def calculate_returns(prices, method='log'):
        """
        Calculate returns from price series.
        
        Args:
            prices: Series of prices
            method: 'log' or 'simple'
        
        Returns:
            Series of returns
        """
        if method == 'log':
            returns = np.log(prices / prices.shift(1))
        else:
            returns = prices.pct_change()
        
        return returns.dropna()
    
    @staticmethod
    def cagr(prices, years):
        """
        Calculate Compound Annual Growth Rate.
        
        Args:
            prices: Series of prices
            years: Number of years
        
        Returns:
            CAGR as decimal (e.g., 0.10 = 10%)
        """
        if len(prices) < 2 or years <= 0:
            return np.nan
        
        start_price = prices.iloc[0]
        end_price = prices.iloc[-1]
        
        if start_price <= 0 or end_price <= 0:
            return np.nan
        
        cagr_val = (end_price / start_price) ** (1 / years) - 1
        return cagr_val
    
    @staticmethod
    def sharpe_ratio(returns, risk_free_rate=0.05, periods_per_year=252, daily_rfr_series=None):
        """
        Calculate Sharpe Ratio.
        
        Args:
            returns: Series of returns
            risk_free_rate: Annual risk-free rate (used if daily_rfr_series not provided)
            periods_per_year: Trading periods per year (default 252 for daily)
            daily_rfr_series: Series of daily risk-free rates (optional, takes precedence)
        
        Returns:
            Sharpe Ratio
        """
        if returns.empty or returns.std() == 0:
            return np.nan
        
        # Use daily RFR series if provided, otherwise use constant rate
        if daily_rfr_series is not None:
            # Align series and convert annualized yields to daily
            aligned = pd.concat([returns, daily_rfr_series], axis=1).dropna()
            if len(aligned) < 2:
                return np.nan
            daily_rfr = aligned.iloc[:, 1] / periods_per_year
            excess_returns = aligned.iloc[:, 0] - daily_rfr
        else:
            rfr_daily = risk_free_rate / periods_per_year
            excess_returns = returns - rfr_daily
        
        sharpe = excess_returns.mean() / excess_returns.std()
        sharpe_annualized = sharpe * np.sqrt(periods_per_year)
        
        return sharpe_annualized
    
    @staticmethod
    def sortino_ratio(returns, risk_free_rate=0.05, periods_per_year=252, daily_rfr_series=None):
        """
        Calculate Sortino Ratio (uses downside deviation instead of std dev).
        
        Args:
            returns: Series of returns
            risk_free_rate: Annual risk-free rate (used if daily_rfr_series not provided)
            periods_per_year: Trading periods per year
            daily_rfr_series: Series of daily risk-free rates (optional, takes precedence)
        
        Returns:
            Sortino Ratio
        """
        if returns.empty or len(returns) < 2:
            return np.nan
        
        # Use daily RFR series if provided, otherwise use constant rate
        if daily_rfr_series is not None:
            aligned = pd.concat([returns, daily_rfr_series], axis=1).dropna()
            if len(aligned) < 2:
                return np.nan
            daily_rfr = aligned.iloc[:, 1] / periods_per_year
            excess_returns = aligned.iloc[:, 0] - daily_rfr
        else:
            rfr_daily = risk_free_rate / periods_per_year
            excess_returns = returns - rfr_daily
        
        # Downside deviation (only negative returns)
        downside_returns = excess_returns[excess_returns < 0]
        if len(downside_returns) == 0:
            return np.nan
        
        downside_deviation = np.sqrt(np.mean(downside_returns ** 2))
        
        if downside_deviation == 0:
            return np.nan
        
        sortino = excess_returns.mean() / downside_deviation
        sortino_annualized = sortino * np.sqrt(periods_per_year)
        
        return sortino_annualized
    
    @staticmethod
    def max_drawdown(prices):
        """
        Calculate Maximum Drawdown.
        
        Args:
            prices: Series of prices
        
        Returns:
            Max drawdown as negative decimal (e.g., -0.35 = -35%)
        """
        if prices.empty or len(prices) < 2:
            return np.nan
        
        cumulative = (1 + MetricsCalculator.calculate_returns(prices)).cumprod()
        running_max = cumulative.expanding().max()
        drawdown = (cumulative - running_max) / running_max
        
        return drawdown.min()
    
    @staticmethod
    def var(returns, confidence=0.95):
        """
        Calculate Value at Risk (parametric method).
        
        Args:
            returns: Series of returns
            confidence: Confidence level (default 95%)
        
        Returns:
            VaR as negative decimal (e.g., -0.025 = potential loss of 2.5%)
        """
        if returns.empty:
            return np.nan
        
        mean_return = returns.mean()
        std_return = returns.std()
        z_score = norm.ppf(1 - confidence)
        
        var = mean_return + z_score * std_return
        return var
    
    @staticmethod
    def cvar(returns, confidence=0.95):
        """
        Calculate Conditional Value at Risk (Expected Shortfall).
        
        Args:
            returns: Series of returns
            confidence: Confidence level (default 95%)
        
        Returns:
            CVaR as negative decimal
        """
        if returns.empty:
            return np.nan
        
        var_threshold = np.percentile(returns, (1 - confidence) * 100)
        cvar = returns[returns <= var_threshold].mean()
        
        return cvar
    
    @staticmethod
    def volatility(returns, periods_per_year=252):
        """
        Calculate annualized volatility.
        
        Args:
            returns: Series of returns
            periods_per_year: Trading periods per year
        
        Returns:
            Annualized volatility as decimal
        """
        if returns.empty or returns.std() == 0:
            return np.nan
        
        return returns.std() * np.sqrt(periods_per_year)
    
    @staticmethod
    def implied_growth_rate(prices, years):
        """
        Calculate annualized implied growth rate (similar to CAGR but using log returns).
        
        Args:
            prices: Series of prices
            years: Number of years
        
        Returns:
            Implied growth rate as decimal
        """
        returns = MetricsCalculator.calculate_returns(prices, method='log')
        
        if returns.empty or years <= 0:
            return np.nan
        
        # Annualized log return
        total_return = returns.sum()
        annualized = total_return / years
        
        return annualized
    
    @staticmethod
    def calculate_beta(asset_returns, market_returns, periods_per_year=252):
        """
        Calculate Beta (systematic risk).
        
        Args:
            asset_returns: Series of asset returns
            market_returns: Series of market returns
            periods_per_year: Trading periods per year
        
        Returns:
            Beta coefficient
        """
        if len(asset_returns) < 2 or len(market_returns) < 2:
            return np.nan
        
        # Align indices
        combined = pd.concat([asset_returns, market_returns], axis=1).dropna()
        if len(combined) < 2:
            return np.nan
        
        asset_rets = combined.iloc[:, 0].values
        market_rets = combined.iloc[:, 1].values
        
        covariance = np.cov(asset_rets, market_rets)[0, 1]
        market_variance = np.var(market_rets, ddof=1)
        
        if market_variance == 0:
            return np.nan
        
        beta = covariance / market_variance
        return beta
    
    @staticmethod
    def calculate_alpha(asset_return, risk_free_rate, beta, market_return):
        """
        Calculate Jensen's Alpha (excess return vs CAPM expectation).
        
        Args:
            asset_return: Annual return of asset
            risk_free_rate: Annual risk-free rate
            beta: Beta of asset
            market_return: Annual market return
        
        Returns:
            Alpha (annualized)
        """
        expected_return = risk_free_rate + beta * (market_return - risk_free_rate)
        alpha = asset_return - expected_return
        
        return alpha
    
    @staticmethod
    def information_ratio(asset_returns, benchmark_returns, periods_per_year=252):
        """
        Calculate Information Ratio (excess return per unit of tracking error).
        
        Args:
            asset_returns: Series of asset returns
            benchmark_returns: Series of benchmark returns
            periods_per_year: Trading periods per year
        
        Returns:
            Information Ratio (annualized)
        """
        if len(asset_returns) < 2 or len(benchmark_returns) < 2:
            return np.nan
        
        # Align indices
        combined = pd.concat([asset_returns, benchmark_returns], axis=1).dropna()
        if len(combined) < 2:
            return np.nan
        
        excess_returns = combined.iloc[:, 0] - combined.iloc[:, 1]
        
        mean_excess = excess_returns.mean()
        tracking_error = excess_returns.std()
        
        if tracking_error == 0:
            return np.nan
        
        ir = (mean_excess / tracking_error) * np.sqrt(periods_per_year)
        return ir
    
    def calculate_all_metrics(self, prices, returns=None, market_prices=None, 
                             years=None, instrument_name=''):
        """
        Calculate all metrics at once.
        
        Args:
            prices: Series of prices
            returns: Pre-calculated returns (optional)
            market_prices: Market benchmark prices for beta/alpha (optional)
            years: Number of years (for CAGR calculation)
            instrument_name: Name for logging
        
        Returns:
            Dictionary with all metrics
        """
        if prices is None or prices.empty:
            logger.warning(f"Empty price data for {instrument_name}")
            return {}
        
        # Calculate returns if not provided
        if returns is None:
            returns = self.calculate_returns(prices)
        
        if returns.empty:
            logger.warning(f"No returns for {instrument_name}")
            return {}
        
        # Default to 1 year if not specified
        if years is None:
            years = 1
        
        metrics = {
            'last_price': prices.iloc[-1],
            'first_price': prices.iloc[0],
            'price_change': prices.iloc[-1] - prices.iloc[0],
            'total_return': ((prices.iloc[-1] - prices.iloc[0]) / prices.iloc[0]),
            'cagr': self.cagr(prices, years),
            'volatility': self.volatility(returns),
            'sharpe_ratio': self.sharpe_ratio(returns, self.risk_free_rate, daily_rfr_series=self.daily_risk_free_rates),
            'sortino_ratio': self.sortino_ratio(returns, self.risk_free_rate, daily_rfr_series=self.daily_risk_free_rates),
            'max_drawdown': self.max_drawdown(prices),
            'var_95': self.var(returns, confidence=0.95),
            'cvar_95': self.cvar(returns, confidence=0.95),
            'implied_growth_rate': self.implied_growth_rate(prices, years),
            'skewness': returns.skew(),
            'kurtosis': returns.kurtosis(),
            'daily_mean_return': returns.mean(),
            'daily_std_dev': returns.std(),
        }
        
        # Beta and Alpha if market data provided
        if market_prices is not None:
            market_returns = self.calculate_returns(market_prices)
            metrics['beta'] = self.calculate_beta(returns, market_returns)
            
            # For alpha, we need annualized returns
            asset_annual_return = returns.mean() * 252
            market_annual_return = market_returns.mean() * 252
            metrics['alpha'] = self.calculate_alpha(
                asset_annual_return, 
                self.risk_free_rate, 
                metrics['beta'], 
                market_annual_return
            )
            metrics['information_ratio'] = self.information_ratio(returns, market_returns)
        
        return metrics

if __name__ == "__main__":
    # Test calculator
    import yfinance as yf
    
    calc = MetricsCalculator(risk_free_rate=0.05)
    
    # Test with Apple
    aapl_prices = yf.download('AAPL', period='5y', progress=False)['Close']
    spy_prices = yf.download('^GSPC', period='5y', progress=False)['Close']
    
    aapl_returns = calc.calculate_returns(aapl_prices)
    spy_returns = calc.calculate_returns(spy_prices)
    
    # Calculate metrics
    metrics = calc.calculate_all_metrics(
        aapl_prices,
        returns=aapl_returns,
        market_prices=spy_prices,
        years=5,
        instrument_name='Apple'
    )
    
    print("\nApple Stock Metrics (5-year):")
    for metric, value in metrics.items():
        if isinstance(value, float):
            print(f"{metric}: {value:.4f}")
        else:
            print(f"{metric}: {value}")
