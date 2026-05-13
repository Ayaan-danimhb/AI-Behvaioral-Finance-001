"""
Historical Data Fetcher
Fetches 5-year historical data for all instruments
"""

import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class HistoricalDataFetcher:
    """Fetches and manages historical OHLCV data for tradeable instruments."""
    
    def __init__(self, data_dir='historical_data', years=5):
        """
        Initialize the data fetcher.
        
        Args:
            data_dir: Directory to store historical data
            years: Number of years of historical data to fetch
        """
        self.data_dir = data_dir
        self.years = years
        self.end_date = datetime.now()
        self.start_date = self.end_date - timedelta(days=years*365)
        
        os.makedirs(data_dir, exist_ok=True)
        logger.info(f"Fetching data from {self.start_date.date()} to {self.end_date.date()}")
    
    def fetch_instrument_data(self, ticker, name=None):
        """
        Fetch OHLCV data for a single instrument.
        
        Args:
            ticker: Stock ticker symbol
            name: Human-readable name (optional)
        
        Returns:
            DataFrame with OHLCV data or None if fetch fails
        """
        try:
            logger.info(f"Fetching data for {name or ticker} ({ticker})...")
            df = yf.download(ticker, start=self.start_date, end=self.end_date, progress=False)
            
            if df.empty:
                logger.warning(f"No data returned for {ticker}")
                return None
            
            # Ensure proper index
            if not isinstance(df.index, pd.DatetimeIndex):
                df.index = pd.to_datetime(df.index)
            
            # Add ticker as column for tracking
            df['Ticker'] = ticker
            df['Name'] = name or ticker
            
            logger.info(f"✓ Fetched {len(df)} trading days for {name or ticker}")
            return df
        
        except Exception as e:
            logger.error(f"Error fetching data for {ticker}: {str(e)}")
            return None
    
    def fetch_multiple_instruments(self, instruments_dict):
        """
        Fetch data for multiple instruments.
        
        Args:
            instruments_dict: {'name': 'ticker', ...}
        
        Returns:
            Dictionary: {'ticker': DataFrame, ...}
        """
        data_dict = {}
        successful = 0
        failed = 0
        
        for name, ticker in instruments_dict.items():
            df = self.fetch_instrument_data(ticker, name)
            if df is not None:
                data_dict[ticker] = df
                successful += 1
            else:
                failed += 1
        
        logger.info(f"Fetch complete: {successful} successful, {failed} failed")
        return data_dict
    
    def save_instrument_data(self, ticker, df, name=None):
        """
        Save instrument data to CSV.
        
        Args:
            ticker: Stock ticker
            df: DataFrame with OHLCV data
            name: Human-readable name for filename
        """
        if df is None or df.empty:
            logger.warning(f"Cannot save empty data for {ticker}")
            return False
        
        # Create filename
        safe_name = name.replace(' ', '_').replace('/', '_').lower() if name else ticker.lower()
        filename = os.path.join(self.data_dir, f"{safe_name}_{ticker}.csv")
        
        try:
            df.to_csv(filename)
            logger.info(f"✓ Saved {filename}")
            return True
        except Exception as e:
            logger.error(f"Error saving data for {ticker}: {str(e)}")
            return False
    
    def save_all_instruments(self, data_dict):
        """
        Save all instrument data to CSV files.
        
        Args:
            data_dict: Dictionary from fetch_multiple_instruments()
        """
        for ticker, df in data_dict.items():
            name = df['Name'].iloc[0] if 'Name' in df.columns else None
            self.save_instrument_data(ticker, df, name)
    
    def load_instrument_data(self, ticker, name=None):
        """
        Load previously saved instrument data.
        
        Args:
            ticker: Stock ticker
            name: Human-readable name (optional, for filename matching)
        
        Returns:
            DataFrame or None if file doesn't exist
        """
        safe_name = name.replace(' ', '_').replace('/', '_').lower() if name else ticker.lower()
        filename = os.path.join(self.data_dir, f"{safe_name}_{ticker}.csv")
        
        if not os.path.exists(filename):
            # Try alternative filename patterns
            alt_filenames = [
                os.path.join(self.data_dir, f"{ticker}.csv"),
                os.path.join(self.data_dir, f"{ticker.lower()}.csv"),
                os.path.join(self.data_dir, f"{safe_name}.csv"),
            ]
            
            for alt_file in alt_filenames:
                if os.path.exists(alt_file):
                    filename = alt_file
                    break
            else:
                logger.warning(f"Data file not found for {ticker}")
                return None
        
        try:
            df = pd.read_csv(filename, parse_dates=['Date'], index_col='Date')
            logger.info(f"✓ Loaded {len(df)} rows for {ticker}")
            return df
        except Exception as e:
            logger.error(f"Error loading data for {ticker}: {str(e)}")
            return None
    
    @staticmethod
    def calculate_returns(df, price_column='Close'):
        """
        Calculate daily returns from price data.
        
        Args:
            df: DataFrame with price data
            price_column: Column name containing prices (default: 'Close')
        
        Returns:
            Series with daily log returns
        """
        return np.log(df[price_column] / df[price_column].shift(1))
    
    @staticmethod
    def forward_fill_missing(df):
        """
        Handle missing data by forward-filling.
        
        Args:
            df: DataFrame with potential missing values
        
        Returns:
            DataFrame with missing values filled
        """
        return df.fillna(method='ffill').fillna(method='bfill')

if __name__ == "__main__":
    from instrument_universe import get_all_instruments
    
    # Test fetcher
    fetcher = HistoricalDataFetcher(years=5)
    
    # Get a subset for testing (to avoid rate limits)
    test_instruments = {
        'Apple': 'AAPL',
        'Microsoft': 'MSFT',
        'S&P 500': '^GSPC',
        'US 3-Month T-Bill': '^IRX',
    }
    
    data = fetcher.fetch_multiple_instruments(test_instruments)
    fetcher.save_all_instruments(data)
