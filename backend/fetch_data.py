"""
Script to fetch Nifty 50 stock data from Yahoo Finance for the last 5 years.
"""
import yfinance as yf
import pandas as pd
import os
from datetime import datetime, timedelta

# Nifty 50 stock symbols (as of common listing)
NIFTY_50_STOCKS = {
    'RELIANCE': 'RELIANCE.NS',
    'TCS': 'TCS.NS',
    'HDFCBANK': 'HDFCBANK.NS',
    'ICICIBANK': 'ICICIBANK.NS',
    'HINDUNILVR': 'HINDUNILVR.NS',
    'INFY': 'INFY.NS',
    'HDFC': 'HDFC.NS',
    'ITC': 'ITC.NS',
    'SBIN': 'SBIN.NS',
    'BHARTIARTL': 'BHARTIARTL.NS',
    'KOTAKBANK': 'KOTAKBANK.NS',
    'LT': 'LT.NS',
    'AXISBANK': 'AXISBANK.NS',
    'ASIANPAINT': 'ASIANPAINT.NS',
    'MARUTI': 'MARUTI.NS',
    'TITAN': 'TITAN.NS',
    'ULTRACEMCO': 'ULTRACEMCO.NS',
    'SUNPHARMA': 'SUNPHARMA.NS',
    'NESTLEIND': 'NESTLEIND.NS',
    'POWERGRID': 'POWERGRID.NS',
    'NTPC': 'NTPC.NS',
    'WIPRO': 'WIPRO.NS',
    'ONGC': 'ONGC.NS',
    'TECHM': 'TECHM.NS',
    'JSWSTEEL': 'JSWSTEEL.NS',
    'HCLTECH': 'HCLTECH.NS',
    'TATAMOTORS': 'TATAMOTORS.NS',
    'BAJFINANCE': 'BAJFINANCE.NS',
    'INDUSINDBK': 'INDUSINDBK.NS',
    'TATASTEEL': 'TATASTEEL.NS',
    'GRASIM': 'GRASIM.NS',
    'ADANIENT': 'ADANIENT.NS',
    'DIVISLAB': 'DIVISLAB.NS',
    'BAJAJFINSV': 'BAJAJFINSV.NS',
    'CIPLA': 'CIPLA.NS',
    'SBILIFE': 'SBILIFE.NS',
    'HDFCLIFE': 'HDFCLIFE.NS',
    'DRREDDY': 'DRREDDY.NS',
    'EICHERMOT': 'EICHERMOT.NS',
    'HEROMOTOCO': 'HEROMOTOCO.NS',
    'BPCL': 'BPCL.NS',
    'ADANIPORTS': 'ADANIPORTS.NS',
    'COALINDIA': 'COALINDIA.NS',
    'M&M': 'M&M.NS',
    'TATACONSUM': 'TATACONSUM.NS',
    'APOLLOHOSP': 'APOLLOHOSP.NS',
    'BRITANNIA': 'BRITANNIA.NS',
    'HINDALCO': 'HINDALCO.NS',
    'MARICO': 'MARICO.NS',
    'NYKAA': 'NYKAA.NS',
    'VEDL': 'VEDL.NS',
    'PIDILITIND': 'PIDILITIND.NS',
    'GODREJCP': 'GODREJCP.NS',
    'DABUR': 'DABUR.NS'
}

def fetch_stock_data(stock_name, symbol, start_date, end_date):
    """Fetch stock data from Yahoo Finance."""
    try:
        print(f"Fetching data for {stock_name} ({symbol})...")
        ticker = yf.Ticker(symbol)
        data = ticker.history(start=start_date, end=end_date)
        
        if data.empty:
            print(f"Warning: No data found for {stock_name}")
            return None
        
        # Keep only necessary columns
        data = data[['Open', 'High', 'Low', 'Close', 'Volume']]
        data.reset_index(inplace=True)
        data.rename(columns={'Date': 'Date'}, inplace=True)
        
        return data
    except Exception as e:
        print(f"Error fetching {stock_name}: {str(e)}")
        return None

def main():
    """Main function to fetch all Nifty 50 stock data."""
    # Create data directory if it doesn't exist
    os.makedirs('data', exist_ok=True)
    
    # Calculate date range (last 5 years)
    end_date = datetime.now()
    start_date = end_date - timedelta(days=5*365)
    
    print(f"Fetching data from {start_date.date()} to {end_date.date()}")
    print(f"Total stocks to fetch: {len(NIFTY_50_STOCKS)}\n")
    
    successful = 0
    failed = 0
    
    for stock_name, symbol in NIFTY_50_STOCKS.items():
        data = fetch_stock_data(stock_name, symbol, start_date, end_date)
        
        if data is not None and not data.empty:
            # Save to CSV
            filename = f"data/{stock_name.lower()}.csv"
            data.to_csv(filename, index=False)
            print(f"✓ Saved {filename} ({len(data)} rows)\n")
            successful += 1
        else:
            print(f"✗ Failed to fetch {stock_name}\n")
            failed += 1
    
    print(f"\n{'='*50}")
    print(f"Fetching complete!")
    print(f"Successful: {successful}")
    print(f"Failed: {failed}")
    print(f"{'='*50}")

if __name__ == "__main__":
    main()

