"""
Scenario and Sensitivity Analysis Module
Performs what-if analysis and stress testing on financial instruments
"""

import numpy as np
import pandas as pd
from metrics_calculator import MetricsCalculator
import logging

logger = logging.getLogger(__name__)

class ScenarioAnalyzer:
    """Performs scenario analysis on instrument returns and metrics."""
    
    # Predefined market scenarios
    SCENARIOS = {
        'Bull Market': {
            'return_shock': 0.20,        # +20% return boost
            'volatility_shock': -0.10,   # -10% volatility reduction
            'beta_multiplier': 1.0,      # Beta unchanged
            'description': 'Strong economic growth, low inflation'
        },
        'Base Case': {
            'return_shock': 0.0,         # No change
            'volatility_shock': 0.0,
            'beta_multiplier': 1.0,
            'description': 'Normal market conditions'
        },
        'Bear Market': {
            'return_shock': -0.25,       # -25% return
            'volatility_shock': 0.30,    # +30% volatility increase
            'beta_multiplier': 1.3,      # Beta increases (more correlated with market decline)
            'description': 'Economic slowdown, rising inflation'
        },
        'Crisis': {
            'return_shock': -0.50,       # -50% return
            'volatility_shock': 0.80,    # +80% volatility increase
            'beta_multiplier': 1.8,      # Beta significantly increases
            'description': 'Financial crisis, market crash'
        },
        'Stagflation': {
            'return_shock': -0.15,       # -15% return
            'volatility_shock': 0.50,    # +50% volatility
            'beta_multiplier': 0.8,      # Some defensive characteristics
            'description': 'High inflation + slow growth'
        },
        'Deflationary': {
            'return_shock': 0.10,        # +10% return (bond boost)
            'volatility_shock': -0.20,   # -20% volatility
            'beta_multiplier': 0.6,      # Lower correlation
            'description': 'Falling prices and rates'
        }
    }
    
    def __init__(self, risk_free_rate=0.05):
        """Initialize scenario analyzer."""
        self.risk_free_rate = risk_free_rate
        self.calculator = MetricsCalculator(risk_free_rate)
    
    @staticmethod
    def shock_returns(returns, return_shock, volatility_shock):
        """
        Apply shocks to returns series.
        
        Args:
            returns: Series of returns
            return_shock: Additive return shock (e.g., -0.25 for -25%)
            volatility_shock: Multiplicative volatility shock (e.g., 0.30 for +30%)
        
        Returns:
            Shocked returns series
        """
        # Apply return shock (mean shift)
        shocked = returns + (return_shock / 252)  # Convert annual to daily
        
        # Apply volatility shock
        if volatility_shock != 0:
            vol_factor = 1 + volatility_shock
            mean = shocked.mean()
            demeaned = shocked - mean
            shocked = mean + (demeaned * vol_factor)
        
        return shocked
    
    def analyze_scenario(self, returns, scenario_name, market_returns=None, beta=None):
        """
        Analyze instrument under a specific scenario.
        
        Args:
            returns: Series of daily returns
            scenario_name: One of the keys in SCENARIOS
            market_returns: Market benchmark returns (optional)
            beta: Current beta (for calculating shocked beta)
        
        Returns:
            Dictionary with base case and scenario metrics
        """
        if scenario_name not in self.SCENARIOS:
            raise ValueError(f"Unknown scenario: {scenario_name}")
        
        scenario = self.SCENARIOS[scenario_name]
        
        # Base case metrics
        base_metrics = {
            'sharpe_ratio': self.calculator.sharpe_ratio(returns, self.risk_free_rate),
            'sortino_ratio': self.calculator.sortino_ratio(returns, self.risk_free_rate),
            'volatility': self.calculator.volatility(returns),
            'max_drawdown': self.calculator.max_drawdown(
                (1 + returns).cumprod() * 100
            ),
            'cagr': self.calculator.cagr(
                (1 + returns).cumprod() * 100,
                years=len(returns) / 252
            ),
        }
        
        # Apply shocks
        shocked_returns = self.shock_returns(
            returns,
            scenario['return_shock'],
            scenario['volatility_shock']
        )
        
        # Scenario metrics
        scenario_metrics = {
            'sharpe_ratio': self.calculator.sharpe_ratio(shocked_returns, self.risk_free_rate),
            'sortino_ratio': self.calculator.sortino_ratio(shocked_returns, self.risk_free_rate),
            'volatility': self.calculator.volatility(shocked_returns),
            'max_drawdown': self.calculator.max_drawdown(
                (1 + shocked_returns).cumprod() * 100
            ),
            'cagr': self.calculator.cagr(
                (1 + shocked_returns).cumprod() * 100,
                years=len(shocked_returns) / 252
            ),
        }
        
        # Shocked beta
        if beta is not None:
            scenario_metrics['beta'] = beta * scenario['beta_multiplier']
        
        # Calculate changes
        changes = {}
        for metric in base_metrics.keys():
            base_val = base_metrics[metric]
            scenario_val = scenario_metrics[metric]
            
            if base_val != 0 and not np.isnan(base_val):
                pct_change = ((scenario_val - base_val) / abs(base_val)) * 100
            else:
                pct_change = 0
            
            changes[metric] = {
                'base': base_val,
                'scenario': scenario_val,
                'change': scenario_val - base_val,
                'pct_change': pct_change
            }
        
        return {
            'scenario': scenario_name,
            'description': scenario['description'],
            'metrics': changes
        }
    
    def analyze_all_scenarios(self, returns, market_returns=None, beta=None):
        """
        Analyze instrument under all predefined scenarios.
        
        Args:
            returns: Series of daily returns
            market_returns: Market benchmark returns (optional)
            beta: Current beta (optional)
        
        Returns:
            Dictionary with all scenario results
        """
        results = {}
        
        for scenario_name in self.SCENARIOS.keys():
            results[scenario_name] = self.analyze_scenario(
                returns,
                scenario_name,
                market_returns=market_returns,
                beta=beta
            )
        
        return results
    
    @staticmethod
    def create_scenario_summary_df(scenario_results):
        """
        Create DataFrame summary of scenario analysis results.
        
        Args:
            scenario_results: Output from analyze_all_scenarios()
        
        Returns:
            DataFrame with scenario comparison
        """
        summary_data = []
        
        for scenario_name, result in scenario_results.items():
            row = {'scenario': scenario_name}
            
            for metric_name, values in result['metrics'].items():
                row[f'{metric_name}_base'] = values['base']
                row[f'{metric_name}_scenario'] = values['scenario']
                row[f'{metric_name}_change'] = values['change']
                row[f'{metric_name}_pct_change'] = values['pct_change']
            
            summary_data.append(row)
        
        return pd.DataFrame(summary_data)


class SensitivityAnalyzer:
    """Performs sensitivity analysis on key parameters."""
    
    def __init__(self, risk_free_rate=0.05):
        """Initialize sensitivity analyzer."""
        self.risk_free_rate = risk_free_rate
        self.calculator = MetricsCalculator(risk_free_rate)
    
    def interest_rate_sensitivity(self, returns, prices, rates_change_range=None):
        """
        Analyze sensitivity to interest rate changes.
        
        Duration-based approach: bonds are more sensitive than stocks.
        
        Args:
            returns: Series of daily returns
            prices: Series of prices (for duration calculation)
            rates_change_range: Range of rate changes to test (default: -2% to +2%)
        
        Returns:
            DataFrame with sensitivity analysis
        """
        if rates_change_range is None:
            rates_change_range = np.linspace(-0.02, 0.02, 9)  # -2% to +2% in 0.5% steps
        
        results = []
        base_sharpe = self.calculator.sharpe_ratio(returns, self.risk_free_rate)
        
        for rate_change in rates_change_range:
            new_rfr = self.risk_free_rate + rate_change
            
            sharpe = self.calculator.sharpe_ratio(returns, new_rfr)
            sharpe_change = sharpe - base_sharpe
            
            results.append({
                'rate_change': rate_change * 100,  # Convert to percentage
                'new_rfr': new_rfr * 100,
                'sharpe_ratio': sharpe,
                'sharpe_change': sharpe_change,
            })
        
        return pd.DataFrame(results)
    
    def volatility_sensitivity(self, returns, vol_change_range=None):
        """
        Analyze sensitivity to volatility changes.
        
        Args:
            returns: Series of daily returns
            vol_change_range: Range of volatility multipliers (default: 0.5x to 2.0x)
        
        Returns:
            DataFrame with sensitivity analysis
        """
        if vol_change_range is None:
            vol_change_range = np.linspace(0.5, 2.0, 9)
        
        results = []
        base_vol = self.calculator.volatility(returns)
        base_sharpe = self.calculator.sharpe_ratio(returns, self.risk_free_rate)
        
        for vol_multiplier in vol_change_range:
            # Scale returns to change volatility
            mean_return = returns.mean()
            demeaned = returns - mean_return
            scaled_returns = mean_return + (demeaned * vol_multiplier)
            
            new_vol = self.calculator.volatility(scaled_returns)
            sharpe = self.calculator.sharpe_ratio(scaled_returns, self.risk_free_rate)
            
            results.append({
                'vol_multiplier': vol_multiplier,
                'new_volatility': new_vol,
                'vol_change_pct': (new_vol / base_vol - 1) * 100,
                'sharpe_ratio': sharpe,
                'sharpe_change': sharpe - base_sharpe,
            })
        
        return pd.DataFrame(results)
    
    def beta_sensitivity(self, returns, market_returns, beta_change_range=None):
        """
        Analyze sensitivity to beta (systematic risk) changes.
        
        Args:
            returns: Series of daily returns
            market_returns: Series of market returns
            beta_change_range: Range of beta multipliers (default: 0.5x to 2.0x)
        
        Returns:
            DataFrame with sensitivity analysis
        """
        if beta_change_range is None:
            beta_change_range = np.linspace(0.5, 2.0, 9)
        
        results = []
        base_beta = self.calculator.calculate_beta(returns, market_returns)
        base_sharpe = self.calculator.sharpe_ratio(returns, self.risk_free_rate)
        
        for beta_multiplier in beta_change_range:
            # Adjust return based on beta change
            mean_return = returns.mean()
            market_mean = market_returns.mean()
            
            # Market exposure component
            market_component = (returns - mean_return) * beta_multiplier
            adjusted_returns = mean_return + market_component
            
            sharpe = self.calculator.sharpe_ratio(adjusted_returns, self.risk_free_rate)
            new_beta = base_beta * beta_multiplier
            
            results.append({
                'beta_multiplier': beta_multiplier,
                'new_beta': new_beta,
                'sharpe_ratio': sharpe,
                'sharpe_change': sharpe - base_sharpe,
            })
        
        return pd.DataFrame(results)
    
    def two_way_sensitivity_table(self, returns, param1_name, param1_range, 
                                 param2_name, param2_range, metric='sharpe_ratio'):
        """
        Create two-way sensitivity table.
        
        Args:
            returns: Series of daily returns
            param1_name: Name of first parameter ('rate', 'volatility', 'beta')
            param1_range: Range of values for param1
            param2_name: Name of second parameter
            param2_range: Range of values for param2
            metric: Metric to calculate ('sharpe_ratio', 'volatility', etc.)
        
        Returns:
            DataFrame with two-way sensitivity table
        """
        sensitivity_table = pd.DataFrame(
            index=param1_range,
            columns=param2_range
        )
        
        for p1_val in param1_range:
            for p2_val in param2_range:
                # Create adjusted returns based on parameters
                adjusted = returns.copy()
                
                # Apply param1 adjustments
                if param1_name == 'volatility':
                    mean = adjusted.mean()
                    adjusted = mean + (adjusted - mean) * p1_val
                elif param1_name == 'return':
                    adjusted = adjusted + (p1_val / 252)
                
                # Apply param2 adjustments
                if param2_name == 'volatility':
                    mean = adjusted.mean()
                    adjusted = mean + (adjusted - mean) * p2_val
                elif param2_name == 'return':
                    adjusted = adjusted + (p2_val / 252)
                
                # Calculate metric
                if metric == 'sharpe_ratio':
                    value = self.calculator.sharpe_ratio(adjusted, self.risk_free_rate)
                elif metric == 'volatility':
                    value = self.calculator.volatility(adjusted)
                elif metric == 'sortino_ratio':
                    value = self.calculator.sortino_ratio(adjusted, self.risk_free_rate)
                else:
                    value = np.nan
                
                sensitivity_table.loc[p1_val, p2_val] = value
        
        return sensitivity_table.astype(float)
    
    @staticmethod
    def tornado_chart_data(sensitivity_results_dict):
        """
        Prepare data for tornado chart showing which variables impact metric most.
        
        Args:
            sensitivity_results_dict: Dictionary of {param_name: sensitivity_df, ...}
        
        Returns:
            DataFrame sorted by impact magnitude
        """
        impact_data = []
        
        for param_name, df in sensitivity_results_dict.items():
            # Get range of impact
            if 'sharpe_change' in df.columns:
                impact_col = 'sharpe_change'
            elif 'sharpe_ratio' in df.columns:
                impact_col = 'sharpe_ratio'
            else:
                continue
            
            max_impact = df[impact_col].max()
            min_impact = df[impact_col].min()
            total_impact = max_impact - min_impact
            
            impact_data.append({
                'parameter': param_name,
                'max_impact': max_impact,
                'min_impact': min_impact,
                'total_impact': abs(total_impact),
            })
        
        # Sort by impact magnitude
        return pd.DataFrame(impact_data).sort_values('total_impact', ascending=False)

if __name__ == "__main__":
    import yfinance as yf
    
    # Test scenario and sensitivity analysis
    print("Testing Scenario and Sensitivity Analysis\n")
    print("="*60)
    
    # Get test data
    aapl_prices = yf.download('AAPL', period='5y', progress=False)['Close']
    spy_prices = yf.download('^GSPC', period='5y', progress=False)['Close']
    
    # Calculate returns
    calc = MetricsCalculator(risk_free_rate=0.05)
    aapl_returns = calc.calculate_returns(aapl_prices)
    spy_returns = calc.calculate_returns(spy_prices)
    
    beta = calc.calculate_beta(aapl_returns, spy_returns)
    
    # Scenario Analysis
    print("\nSCENARIO ANALYSIS - Apple Stock")
    print("="*60)
    scenario_analyzer = ScenarioAnalyzer(risk_free_rate=0.05)
    
    scenario_results = scenario_analyzer.analyze_all_scenarios(
        aapl_returns,
        market_returns=spy_returns,
        beta=beta
    )
    
    scenario_df = scenario_analyzer.create_scenario_summary_df(scenario_results)
    print(scenario_df.to_string())
    
    # Sensitivity Analysis
    print("\n\nSENSITIVITY ANALYSIS - Apple Stock")
    print("="*60)
    sensitivity_analyzer = SensitivityAnalyzer(risk_free_rate=0.05)
    
    print("\nInterest Rate Sensitivity:")
    ir_sensitivity = sensitivity_analyzer.interest_rate_sensitivity(aapl_returns, aapl_prices)
    print(ir_sensitivity.to_string())
    
    print("\n\nVolatility Sensitivity:")
    vol_sensitivity = sensitivity_analyzer.volatility_sensitivity(aapl_returns)
    print(vol_sensitivity.to_string())
