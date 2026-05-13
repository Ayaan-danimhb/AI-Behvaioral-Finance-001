# This code gathers market indices data each day and saves it to separate csv files.

# Importing necessary libraries
import yfinance as yf
import pandas as pd
import datetime
import os

# Define indices to track
INDICES = {
    'S&P 500': '^GSPC',
    'Dow Jones Industrial Average': '^DJI',
    'NASDAQ Composite': '^IXIC',
    'Russell 2000': '^RUT',
    'US 3-Month T-Bill': '^IRX'
}

# Data storage directory
DATA_DIR = 'market_data'
os.makedirs(DATA_DIR, exist_ok=True)


def get_index_data(ticker, index_name):
    """
    Fetch the latest index data and calculate metrics.
    Handles market holidays by using the previous trading day for return calculations.
    
    Returns a dictionary with:
    - close: Closing price
    - open: Opening price
    - high: High price
    - low: Low price
    - volume: Trading volume
    - spread: High - Low
    - return_pct: Percentage return vs previous trading day
    - is_holiday: Whether today is a market holiday
    """
    try:
        # Fetch last 5 days of data to ensure we have 2+ trading days
        df = yf.download(ticker, period='5d', progress=False)
        
        if df.empty or len(df) < 2:
            print(f"Warning: Unable to fetch data for {index_name} ({ticker})")
            return None
        
        # Most recent trading day data
        current = df.iloc[-1]
        previous = df.iloc[-2]
        
        # Check if today is a market holiday
        today = datetime.datetime.now().date()
        most_recent_trading_day = current.name.date()
        is_holiday = most_recent_trading_day < today
        
        # Calculate metrics
        close = float(current['Close'].item() if hasattr(current['Close'], 'item') else current['Close'])
        volume = int(current['Volume'].item() if hasattr(current['Volume'], 'item') else current['Volume'])
        high = float(current['High'].item() if hasattr(current['High'], 'item') else current['High'])
        low = float(current['Low'].item() if hasattr(current['Low'], 'item') else current['Low'])
        spread = high - low
        previous_close = float(previous['Close'].item() if hasattr(previous['Close'], 'item') else previous['Close'])
        return_pct = ((close - previous_close) / previous_close) * 100
        
        return {
            'DateTime': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'Close': round(close, 2),
            'Open': round(current['Open'], 2),
            'High': round(high, 2),
            'Low': round(low, 2),
            'Spread': round(spread, 2),
            'Volume': int(volume),
            'Return_Pct': round(return_pct, 2),
            'Is_Holiday': is_holiday,
            'Last_Trading_Day': most_recent_trading_day.strftime('%Y-%m-%d')
        }
    
    except Exception as e:
        print(f"Error fetching data for {index_name}: {str(e)}")
        return None


def get_tbill_data(ticker, index_name):
    """
    Fetch T-Bill yield data and calculate metrics including daily yield.
    The Close value represents the annualized yield.
    Daily_Yield is calculated as annualized yield / 365.
    """
    try:
        # Fetch last 5 days of data to ensure we have 2+ trading days
        df = yf.download(ticker, period='5d', progress=False)
        
        if df.empty or len(df) < 2:
            print(f"Warning: Unable to fetch data for {index_name} ({ticker})")
            return None
        
        # Most recent trading day data
        current = df.iloc[-1]
        previous = df.iloc[-2]
        
        # Check if today is a market holiday
        today = datetime.datetime.now().date()
        most_recent_trading_day = current.name.date()
        is_holiday = most_recent_trading_day < today
        
        # Calculate metrics
        annualized_yield = float(current['Close'].item() if hasattr(current['Close'], 'item') else current['Close'])
        daily_yield = annualized_yield / 365
        volume = int(current['Volume'].item() if hasattr(current['Volume'], 'item') else current['Volume'])
        high = float(current['High'].item() if hasattr(current['High'], 'item') else current['High'])
        low = float(current['Low'].item() if hasattr(current['Low'], 'item') else current['Low'])
        spread = high - low
        previous_yield = float(previous['Close'].item() if hasattr(previous['Close'], 'item') else previous['Close'])
        yield_change_bps = (annualized_yield - previous_yield) * 100  # Change in basis points
        
        return {
            'DateTime': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'Annualized_Yield': round(annualized_yield, 4),
            'Daily_Yield': round(daily_yield, 6),
            'Open': round(current['Open'], 2),
            'High': round(high, 2),
            'Low': round(low, 2),
            'Spread': round(spread, 2),
            'Volume': int(volume),
            'Yield_Change_BPS': round(yield_change_bps, 2),
            'Is_Holiday': is_holiday,
            'Last_Trading_Day': most_recent_trading_day.strftime('%Y-%m-%d')
        }
    
    except Exception as e:
        print(f"Error fetching data for {index_name}: {str(e)}")
        return None


def save_index_data(index_name, ticker):
    """
    Fetch index data and save/append to CSV file.
    Notifies if it's a market holiday.
    Uses specialized function for T-Bills.
    """
    # Use specialized T-Bill function for treasury bills
    if 'T-Bill' in index_name:
        data = get_tbill_data(ticker, index_name)
    else:
        data = get_index_data(ticker, index_name)
    
    if data is None:
        return
    
    # Notify if market is closed for holiday
    if data['Is_Holiday']:
        print(f"ℹ  {index_name}: MARKET HOLIDAY - Using last trading day ({data['Last_Trading_Day']})")
    
    # Create filename from index name
    filename = os.path.join(DATA_DIR, f"{index_name.replace(' ', '_').lower()}.csv")
    
    # Create DataFrame
    df_new = pd.DataFrame([data])
    
    # If file exists, append; otherwise, create new
    if os.path.exists(filename):
        df_existing = pd.read_csv(filename)
        df_combined = pd.concat([df_existing, df_new], ignore_index=True)
        df_combined.to_csv(filename, index=False)
        print(f"✓ Updated {filename}")
    else:
        df_new.to_csv(filename, index=False)
        print(f"✓ Created {filename}")


def update_all_indices():
    """
    Fetch and save data for all tracked indices.
    """
    print(f"\nUpdating indices at {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("-" * 50)
    
    for index_name, ticker in INDICES.items():
        save_index_data(index_name, ticker)
    
    print("-" * 50)


# Run the update
if __name__ == "__main__":
    update_all_indices()

