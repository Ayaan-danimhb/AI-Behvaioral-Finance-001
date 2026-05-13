"""
CSV Export and Reporting Module
Exports metrics to individual and combined CSV files
"""

import pandas as pd
import os
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class MetricsReporter:
    """Handles export of metrics to CSV files."""
    
    def __init__(self, output_dir='metrics_reports'):
        """
        Initialize reporter.
        
        Args:
            output_dir: Directory for storing reports
        """
        self.output_dir = output_dir
        self.individual_dir = os.path.join(output_dir, 'individual_instruments')
        self.combined_dir = os.path.join(output_dir, 'combined_reports')
        
        os.makedirs(self.individual_dir, exist_ok=True)
        os.makedirs(self.combined_dir, exist_ok=True)
        
        logger.info(f"Reports will be saved to {output_dir}")
    
    def save_instrument_metrics(self, instrument_name, ticker, metrics_row):
        """
        Save individual instrument metrics to CSV.
        
        Args:
            instrument_name: Human-readable name
            ticker: Ticker symbol
            metrics_row: Dictionary with flattened metrics
        
        Returns:
            Path to saved file
        """
        # Create filename
        safe_name = instrument_name.replace(' ', '_').replace('/', '_').lower()
        filename = os.path.join(self.individual_dir, f"{safe_name}_{ticker}.csv")
        
        try:
            df = pd.DataFrame([metrics_row])
            df.to_csv(filename, index=False)
            logger.info(f"✓ Saved metrics for {instrument_name} to {filename}")
            return filename
        except Exception as e:
            logger.error(f"Error saving metrics for {ticker}: {str(e)}")
            return None
    
    def save_combined_metrics(self, all_metrics_list, report_name='combined_metrics'):
        """
        Save combined metrics for all instruments to CSV.
        
        Args:
            all_metrics_list: List of dictionaries (one per instrument)
            report_name: Name for the report file
        
        Returns:
            Path to saved file
        """
        try:
            df = pd.DataFrame(all_metrics_list)
            
            # Sort by instrument name
            if 'instrument_name' in df.columns:
                df = df.sort_values('instrument_name').reset_index(drop=True)
            
            # Create filename with timestamp
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = os.path.join(
                self.combined_dir,
                f"{report_name}_{timestamp}.csv"
            )
            
            df.to_csv(filename, index=False)
            logger.info(f"✓ Saved combined metrics: {filename}")
            logger.info(f"  Rows: {len(df)}, Columns: {len(df.columns)}")
            
            return filename
        except Exception as e:
            logger.error(f"Error saving combined metrics: {str(e)}")
            return None
    
    @staticmethod
    def create_metrics_summary_sheet(summary_df):
        """
        Create a nicely formatted summary sheet.
        
        Args:
            summary_df: DataFrame with combined metrics
        
        Returns:
            Formatted DataFrame for display/export
        """
        # Select key columns for summary (if they exist)
        key_metrics = [
            'instrument_name', 'ticker', 'category',
            'cagr_annual', 'volatility_annual', 'sharpe_ratio_annual',
            'sortino_ratio_annual', 'max_drawdown_annual', 'beta_annual',
            'alpha_annual', 'var_95_annual', 'cvar_95_annual'
        ]
        
        available_cols = [col for col in key_metrics if col in summary_df.columns]
        
        if available_cols:
            summary = summary_df[available_cols].copy()
        else:
            summary = summary_df.copy()
        
        return summary
    
    def save_category_summaries(self, combined_df, categories_dict):
        """
        Save separate CSV files for each instrument category.
        
        Args:
            combined_df: Combined metrics DataFrame
            categories_dict: Dictionary mapping ticker to category
        
        Returns:
            Dictionary mapping category to saved filepath
        """
        if 'ticker' not in combined_df.columns:
            logger.warning("Cannot create category summaries - no ticker column")
            return {}
        
        # Add category column
        combined_df['category'] = combined_df['ticker'].map(categories_dict)
        
        saved_files = {}
        
        # Save one file per category
        for category in combined_df['category'].unique():
            if pd.isna(category):
                continue
            
            category_df = combined_df[combined_df['category'] == category]
            
            safe_category = category.replace(' ', '_').replace('/', '_').lower()
            filename = os.path.join(
                self.combined_dir,
                f"category_{safe_category}.csv"
            )
            
            try:
                category_df.to_csv(filename, index=False)
                saved_files[category] = filename
                logger.info(f"✓ Saved {category} metrics ({len(category_df)} instruments)")
            except Exception as e:
                logger.error(f"Error saving {category} summary: {str(e)}")
        
        return saved_files
    
    def create_summary_statistics(self, combined_df, metrics_columns=None):
        """
        Create summary statistics across all instruments.
        
        Args:
            combined_df: Combined metrics DataFrame
            metrics_columns: List of metric columns to summarize (optional)
        
        Returns:
            DataFrame with summary statistics
        """
        # Get numeric columns
        numeric_df = combined_df.select_dtypes(include=['number'])
        
        if metrics_columns:
            numeric_df = numeric_df[[col for col in metrics_columns if col in numeric_df.columns]]
        
        stats = pd.DataFrame({
            'mean': numeric_df.mean(),
            'median': numeric_df.median(),
            'std': numeric_df.std(),
            'min': numeric_df.min(),
            'max': numeric_df.max(),
            'count': numeric_df.count(),
        })
        
        return stats.T
    
    def save_summary_statistics(self, combined_df, stats_name='summary_statistics'):
        """
        Save summary statistics to CSV.
        
        Args:
            combined_df: Combined metrics DataFrame
            stats_name: Name for the statistics file
        
        Returns:
            Path to saved file
        """
        stats_df = self.create_summary_statistics(combined_df)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = os.path.join(
            self.combined_dir,
            f"{stats_name}_{timestamp}.csv"
        )
        
        try:
            stats_df.to_csv(filename)
            logger.info(f"✓ Saved summary statistics: {filename}")
            return filename
        except Exception as e:
            logger.error(f"Error saving summary statistics: {str(e)}")
            return None
    
    def generate_full_report(self, all_instruments_metrics, categories_dict=None, report_prefix='analysis'):
        """
        Generate complete report suite (combined metrics, category summaries, statistics).
        
        Args:
            all_instruments_metrics: List of metric dictionaries for all instruments
            categories_dict: Dictionary mapping ticker to category (optional)
            report_prefix: Prefix for report filenames
        
        Returns:
            Dictionary with paths to all generated files
        """
        report_files = {}
        
        # Save combined metrics
        combined_path = self.save_combined_metrics(all_instruments_metrics, f"{report_prefix}_combined")
        if combined_path:
            report_files['combined'] = combined_path
        
        # Load combined dataframe
        if combined_path:
            combined_df = pd.read_csv(combined_path)
            
            # Save summary statistics
            stats_path = self.save_summary_statistics(combined_df, f"{report_prefix}_statistics")
            if stats_path:
                report_files['statistics'] = stats_path
            
            # Save category summaries if available
            if categories_dict:
                category_files = self.save_category_summaries(combined_df.copy(), categories_dict)
                report_files['categories'] = category_files
        
        # Print summary
        print(f"\n{'='*60}")
        print(f"Report Generation Complete - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*60}")
        print(f"Output Directory: {self.output_dir}")
        print(f"\nGenerated Files:")
        for file_type, path in report_files.items():
            if isinstance(path, dict):
                print(f"\n  {file_type.upper()}:")
                for category, filepath in path.items():
                    print(f"    - {category}: {filepath}")
            else:
                print(f"  {file_type}: {path}")
        print(f"{'='*60}\n")
        
        return report_files
    
    @staticmethod
    def compare_instruments(combined_df, metric_name, top_n=10):
        """
        Compare instruments based on a specific metric.
        
        Args:
            combined_df: Combined metrics DataFrame
            metric_name: Name of metric column to compare
            top_n: Number of top/bottom instruments to show
        
        Returns:
            DataFrame with top and bottom performers
        """
        if metric_name not in combined_df.columns:
            logger.warning(f"Metric {metric_name} not found in data")
            return None
        
        # Remove NaN values
        valid_df = combined_df[['instrument_name', 'ticker', metric_name]].dropna()
        
        # Sort by metric
        sorted_df = valid_df.sort_values(metric_name, ascending=False)
        
        top = sorted_df.head(top_n)
        bottom = sorted_df.tail(top_n)
        
        comparison = pd.concat([
            top.assign(rank='Top'),
            bottom.assign(rank='Bottom')
        ])
        
        return comparison

if __name__ == "__main__":
    # Test reporter
    reporter = MetricsReporter()
    
    # Create sample data
    sample_metrics = [
        {
            'instrument_name': 'Apple',
            'ticker': 'AAPL',
            'sharpe_ratio_annual': 1.45,
            'max_drawdown_annual': -0.35,
            'cagr_annual': 0.28,
        },
        {
            'instrument_name': 'Microsoft',
            'ticker': 'MSFT',
            'sharpe_ratio_annual': 1.38,
            'max_drawdown_annual': -0.32,
            'cagr_annual': 0.26,
        },
    ]
    
    # Save
    print("Testing MetricsReporter...")
    reporter.save_combined_metrics(sample_metrics, 'test_report')
