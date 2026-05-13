"""
CAPM (Capital Asset Pricing Model) Analysis Module
Detailed regression analysis for individual securities and portfolios
"""

import numpy as np
import pandas as pd
from scipy import stats
import logging

logger = logging.getLogger(__name__)

class CAPMAnalyzer:
    """Performs detailed CAPM analysis including regression statistics."""
    
    def __init__(self, risk_free_rate=0.05):
        """
        Initialize CAPM analyzer.
        
        Args:
            risk_free_rate: Annual risk-free rate
        """
        self.risk_free_rate = risk_free_rate
    
    @staticmethod
    def calculate_returns(prices):
        """Calculate log returns from prices."""
        return np.log(prices / prices.shift(1)).dropna()
    
    def run_capm_regression(self, asset_returns, market_returns, periods_per_year=252):
        """
        Run CAPM regression analysis.
        
        Args:
            asset_returns: Series of asset returns
            market_returns: Series of market returns
            periods_per_year: Trading periods per year
        
        Returns:
            Dictionary with regression results
        """
        # Align data
        combined = pd.concat([asset_returns, market_returns], axis=1).dropna()
        
        if len(combined) < 3:
            logger.warning("Insufficient data for regression")
            return {}
        
        asset_rets = combined.iloc[:, 0].values
        market_rets = combined.iloc[:, 1].values
        
        # Annualize excess returns for regression
        asset_excess = asset_rets * periods_per_year - self.risk_free_rate
        market_excess = market_rets * periods_per_year
        
        # Run OLS regression
        n = len(asset_excess)
        
        # Calculate means
        mean_asset = np.mean(asset_excess)
        mean_market = np.mean(market_excess)
        
        # Calculate beta (slope)
        numerator = np.sum((market_excess - mean_market) * (asset_excess - mean_asset))
        denominator = np.sum((market_excess - mean_market) ** 2)
        
        if denominator == 0:
            logger.warning("Zero variance in market returns")
            return {}
        
        beta = numerator / denominator
        alpha = mean_asset - beta * mean_market
        
        # Calculate residuals and R-squared
        predicted = alpha + beta * market_excess
        residuals = asset_excess - predicted
        
        # Sum of squares
        ss_total = np.sum((asset_excess - mean_asset) ** 2)
        ss_residual = np.sum(residuals ** 2)
        
        if ss_total == 0:
            r_squared = 0
        else:
            r_squared = 1 - (ss_residual / ss_total)
        
        # Standard errors
        residual_std_error = np.sqrt(ss_residual / (n - 2))
        
        var_market_excess = np.sum((market_excess - mean_market) ** 2)
        se_beta = residual_std_error / np.sqrt(var_market_excess) if var_market_excess > 0 else np.nan
        se_alpha = residual_std_error * np.sqrt(1/n + mean_market**2 / var_market_excess)
        
        # t-statistics
        t_beta = beta / se_beta if not np.isnan(se_beta) and se_beta != 0 else np.nan
        t_alpha = alpha / se_alpha if se_alpha != 0 else np.nan
        
        # p-values
        p_value_beta = 2 * (1 - stats.t.cdf(abs(t_beta), n - 2)) if not np.isnan(t_beta) else np.nan
        p_value_alpha = 2 * (1 - stats.t.cdf(abs(t_alpha), n - 2)) if not np.isnan(t_alpha) else np.nan
        
        # Correlation
        correlation = np.corrcoef(asset_excess, market_excess)[0, 1]
        
        return {
            'alpha': alpha,
            'beta': beta,
            'r_squared': r_squared,
            'adjusted_r_squared': 1 - (1 - r_squared) * (n - 1) / (n - 2),
            'residual_std_error': residual_std_error,
            'se_alpha': se_alpha,
            'se_beta': se_beta,
            't_alpha': t_alpha,
            't_beta': t_beta,
            'p_value_alpha': p_value_alpha,
            'p_value_beta': p_value_beta,
            'correlation': correlation,
            'observations': n,
        }
    
    def run_capm_for_multiple_assets(self, assets_dict, market_returns, periods_per_year=252):
        """
        Run CAPM regression for multiple assets.
        
        Args:
            assets_dict: Dictionary of {name: returns_series, ...}
            market_returns: Market returns series
            periods_per_year: Trading periods per year
        
        Returns:
            DataFrame with CAPM results for all assets
        """
        results = []
        
        for asset_name, asset_rets in assets_dict.items():
            capm_result = self.run_capm_regression(asset_rets, market_returns, periods_per_year)
            
            if capm_result:
                capm_result['asset'] = asset_name
                results.append(capm_result)
        
        return pd.DataFrame(results)
    
    @staticmethod
    def calculate_portfolio_capm(portfolio_returns, market_returns, weights=None):
        """
        Calculate CAPM metrics for a portfolio.
        
        Args:
            portfolio_returns: Series of portfolio returns
            market_returns: Series of market returns
            weights: Weights of portfolio components (optional)
        
        Returns:
            CAPM metrics for portfolio
        """
        # Portfolio level metrics
        portfolio_annual_return = portfolio_returns.mean() * 252
        portfolio_std = portfolio_returns.std() * np.sqrt(252)
        
        # Correlation with market
        combined = pd.concat([portfolio_returns, market_returns], axis=1).dropna()
        correlation = combined.iloc[:, 0].corr(combined.iloc[:, 1])
        
        # Covariance with market
        covariance = np.cov(combined.iloc[:, 0], combined.iloc[:, 1])[0, 1]
        market_variance = np.var(combined.iloc[:, 1], ddof=1)
        
        portfolio_beta = covariance / market_variance if market_variance > 0 else np.nan
        
        return {
            'portfolio_return': portfolio_annual_return,
            'portfolio_std': portfolio_std,
            'portfolio_beta': portfolio_beta,
            'correlation_with_market': correlation,
        }
    
    def calculate_factor_exposures(self, asset_returns, factor_dict, periods_per_year=252):
        """
        Calculate exposure to multiple factors (Fama-French style).
        
        Args:
            asset_returns: Series of asset returns
            factor_dict: Dictionary of {factor_name: factor_returns, ...}
            periods_per_year: Trading periods per year
        
        Returns:
            Dictionary with factor loadings and statistics
        """
        # Align all data
        combined = pd.concat([asset_returns] + list(factor_dict.values()), axis=1).dropna()
        
        if len(combined) < len(factor_dict) + 2:
            logger.warning("Insufficient data for factor analysis")
            return {}
        
        y = combined.iloc[:, 0].values * periods_per_year
        X = combined.iloc[:, 1:].values
        
        # Add constant
        X_with_const = np.column_stack([np.ones(len(X)), X])
        
        # OLS
        try:
            beta_coef = np.linalg.lstsq(X_with_const, y, rcond=None)[0]
        except:
            logger.error("Error in factor regression")
            return {}
        
        predicted = X_with_const @ beta_coef
        residuals = y - predicted
        
        n = len(y)
        k = X_with_const.shape[1]
        
        # R-squared
        ss_total = np.sum((y - np.mean(y)) ** 2)
        ss_residual = np.sum(residuals ** 2)
        r_squared = 1 - (ss_residual / ss_total)
        
        result = {
            'alpha': beta_coef[0],
            'r_squared': r_squared,
            'adjusted_r_squared': 1 - (1 - r_squared) * (n - 1) / (n - k),
            'residual_std_error': np.sqrt(ss_residual / (n - k)),
            'observations': n,
        }
        
        # Add factor loadings
        for idx, factor_name in enumerate(factor_dict.keys()):
            result[f'{factor_name}_loading'] = beta_coef[idx + 1]
        
        return result
    
    @staticmethod
    def calculate_efficient_frontier(returns_df, risk_free_rate=0.05, num_portfolios=5000):
        """
        Calculate efficient frontier for a set of assets.
        
        Args:
            returns_df: DataFrame of asset returns
            risk_free_rate: Risk-free rate for Sharpe ratio
            num_portfolios: Number of random portfolios to generate
        
        Returns:
            DataFrame with efficient frontier points
        """
        n_assets = len(returns_df.columns)
        
        # Calculate covariance matrix
        cov_matrix = returns_df.cov() * 252
        mean_returns = returns_df.mean() * 252
        
        results = []
        
        for _ in range(num_portfolios):
            # Random weights
            weights = np.random.random(n_assets)
            weights /= np.sum(weights)
            
            # Portfolio return and volatility
            portfolio_return = np.sum(weights * mean_returns)
            portfolio_std = np.sqrt(weights @ cov_matrix @ weights)
            
            # Sharpe ratio
            sharpe = (portfolio_return - risk_free_rate) / portfolio_std if portfolio_std > 0 else 0
            
            results.append({
                'return': portfolio_return,
                'volatility': portfolio_std,
                'sharpe_ratio': sharpe,
                'weights': weights,
            })
        
        return pd.DataFrame(results)

if __name__ == "__main__":
    import yfinance as yf
    
    # Test CAPM analyzer
    analyzer = CAPMAnalyzer(risk_free_rate=0.05)
    
    # Fetch test data
    aapl = yf.download('AAPL', period='5y', progress=False)['Close']
    spy = yf.download('^GSPC', period='5y', progress=False)['Close']
    
    aapl_returns = analyzer.calculate_returns(aapl)
    spy_returns = analyzer.calculate_returns(spy)
    
    # Run regression
    print("CAPM Regression Analysis - Apple vs S&P 500")
    print("=" * 50)
    
    capm_results = analyzer.run_capm_regression(aapl_returns, spy_returns)
    
    for key, value in capm_results.items():
        if isinstance(value, float):
            print(f"{key:<30} {value:.6f}")
        else:
            print(f"{key:<30} {value}")
