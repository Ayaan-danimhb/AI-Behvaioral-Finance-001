"""
Instrument Universe Definition
Defines all tradeable instruments for analysis: stocks, ETFs, bonds, options, futures, REITs
"""

# Market Indices (for benchmarking and CAPM calculations)
MARKET_INDICES = {
    'S&P 500': '^GSPC',
    'Dow Jones Industrial Average': '^DJI',
    'NASDAQ Composite': '^IXIC',
    'Russell 2000': '^RUT',
}

# Risk-Free Rate
RISK_FREE_RATE = {
    'US 3-Month T-Bill': '^IRX',  # Used as proxy for risk-free rate
}

# Equities (Large-cap, Mid-cap, Small-cap stocks)
EQUITIES = {
    # Large-cap tech
    'Apple': 'AAPL',
    'Microsoft': 'MSFT',
    'Google/Alphabet': 'GOOGL',
    'Amazon': 'AMZN',
    'Tesla': 'TSLA',
    'Nvidia': 'NVDA',
    'Meta': 'META',
    'Berkshire Hathaway': 'BRK.B',
    
    # Large-cap financials
    'JPMorgan Chase': 'JPM',
    'Bank of America': 'BAC',
    'Goldman Sachs': 'GS',
    
    # Large-cap healthcare
    'Johnson & Johnson': 'JNJ',
    'Pfizer': 'PFE',
    'UnitedHealth': 'UNH',
    
    # Mid-cap growth
    'CrowdStrike': 'CRWD',
    'Datadog': 'DDOG',
    
    # Small-cap
    'Shopify': 'SHOP',
    'Zoom': 'ZM',
}

# ETFs (Broad exposure and specialized sectors)
ETFS = {
    # Broad market ETFs
    'Vanguard S&P 500 ETF': 'VOO',
    'iShares Core S&P 500 ETF': 'IVV',
    'SPDR S&P 500 ETF': 'SPY',
    
    # Nasdaq-100
    'Invesco QQQ Trust': 'QQQ',
    'Invesco Nasdaq-100 ETF': 'QQQM',
    
    # Sector ETFs
    'Technology Select Sector SPDR': 'XLK',
    'Financial Select Sector SPDR': 'XLF',
    'Healthcare Select Sector SPDR': 'XLV',
    'Consumer Discretionary SPDR': 'XLY',
    'Industrials Select Sector SPDR': 'XLI',
    
    # Bond ETFs
    'iShares Core U.S. Aggregate Bond ETF': 'AGG',
    'Vanguard Total Bond Market Index Fund': 'BND',
    'iShares 7-10 Year Treasury Bond ETF': 'IEF',
    
    # International
    'Vanguard FTSE Developed Markets ETF': 'VEA',
    'iShares MSCI EAFE ETF': 'EFA',
    
    # Alternatives
    'Invesco QQQ Trust': 'QQQ',
}

# Bonds (Fixed Income)
BONDS = {
    # Treasury bonds (various maturities)
    'US 3-Year Treasury Note': 'TNX',  # Approximate via yield
    'US 10-Year Treasury Note': '^TNX',
    'US 20-Year Treasury Bond': 'TLT',  # ETF proxy
    'US 30-Year Treasury Bond': 'VGIT',  # ETF proxy
    
    # Corporate bonds (via ETFs)
    'iShares Investment Grade Corporate Bond ETF': 'LQD',
    'iShares High Yield Corporate Bond ETF': 'HYG',
    'iShares TIPS Bond ETF': 'TIP',
}

# REITs (Real Estate Investment Trusts)
REITS = {
    'Vanguard Real Estate ETF': 'VNQ',
    'iShares U.S. Real Estate ETF': 'IYR',
    'Realty Income Corporation': 'O',
    'Digital Realty Trust': 'DLR',
    'Crown Castle Inc': 'CCI',
    'Prologis Inc': 'PLD',
}

# Commodities (via ETFs/Futures proxies)
COMMODITIES = {
    'SPDR Gold Shares': 'GLD',
    'Invesco QQQ Trust': 'USO',  # Oil
    'Invesco DB Commodity Index Tracking Fund': 'DBC',
}

# Combine all into a single universe
INSTRUMENT_UNIVERSE = {
    'indices': MARKET_INDICES,
    'risk_free_rate': RISK_FREE_RATE,
    'equities': EQUITIES,
    'etfs': ETFS,
    'bonds': BONDS,
    'reits': REITS,
    'commodities': COMMODITIES,
}

def get_all_instruments():
    """
    Return all instruments as a flat dictionary.
    Format: {'name': 'ticker', ...}
    """
    all_instruments = {}
    
    for category in INSTRUMENT_UNIVERSE.values():
        all_instruments.update(category)
    
    return all_instruments

def get_instruments_by_category(category):
    """
    Get instruments filtered by category.
    
    Args:
        category: One of 'indices', 'risk_free_rate', 'equities', 'etfs', 'bonds', 'reits', 'commodities'
    
    Returns:
        Dictionary of {'name': 'ticker', ...}
    """
    if category not in INSTRUMENT_UNIVERSE:
        raise ValueError(f"Invalid category: {category}. Must be one of {list(INSTRUMENT_UNIVERSE.keys())}")
    
    return INSTRUMENT_UNIVERSE[category]

def get_ticker_symbol(instrument_name):
    """
    Get ticker symbol for a given instrument name.
    
    Args:
        instrument_name: Human-readable name of instrument
    
    Returns:
        Ticker symbol or None if not found
    """
    all_instruments = get_all_instruments()
    return all_instruments.get(instrument_name)

if __name__ == "__main__":
    # Quick test
    print("All Instruments Summary:")
    for category, instruments in INSTRUMENT_UNIVERSE.items():
        print(f"\n{category.upper()}: {len(instruments)} instruments")
        for name, ticker in list(instruments.items())[:3]:
            print(f"  - {name}: {ticker}")
