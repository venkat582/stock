"""
Utility functions for predictions, metrics, and graph generation.
"""
import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'

import numpy as np
import pandas as pd
import pickle
import tensorflow as tf
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
from sklearn.preprocessing import MinMaxScaler
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import base64
import io
import warnings
warnings.filterwarnings('ignore')

LOOKBACK = 60

# Optimize TensorFlow
tf.config.threading.set_intra_op_parallelism_threads(2)
tf.config.threading.set_inter_op_parallelism_threads(2)
tf.config.run_functions_eagerly(False)

def load_model_and_scaler(stock_name):
    """Load pre-trained model and scaler for a stock."""
    try:
        model_path = f'models/{stock_name.lower()}_model.h5'
        scaler_path = f'scalers/{stock_name.lower()}_scaler.pkl'
        
        model = tf.keras.models.load_model(model_path, compile=False)
        
        try:
            gpus = tf.config.experimental.list_physical_devices('GPU')
            if gpus:
                for gpu in gpus:
                    tf.config.experimental.set_memory_growth(gpu, True)
        except:
            pass
        
        with open(scaler_path, 'rb') as f:
            scaler = pickle.load(f)
        
        return model, scaler
    except Exception as e:
        raise Exception(f"Error loading model/scaler for {stock_name}: {str(e)}")

def load_stock_data(stock_name):
    """Load stock data from CSV."""
    try:
        df = pd.read_csv(f'data/{stock_name.lower()}.csv')
        
        # Handle different date column names
        date_col = None
        for col in ['Date', 'date', 'DATE', 'Datetime', 'datetime']:
            if col in df.columns:
                date_col = col
                break
        
        if date_col:
            df['Date'] = pd.to_datetime(df[date_col])
        else:
            df['Date'] = pd.date_range(end=pd.Timestamp.now(), periods=len(df), freq='D')
        
        # Ensure Close column exists
        if 'Close' not in df.columns:
            for col in ['close', 'CLOSE', 'Close Price', 'Adj Close']:
                if col in df.columns:
                    df['Close'] = df[col]
                    break
        
        if 'Close' not in df.columns:
            raise ValueError(f"'Close' column not found. Available: {list(df.columns)}")
        
        return df
    except Exception as e:
        raise Exception(f"Error loading data for {stock_name}: {str(e)}")

def generate_predictions(model, scaler, data, lookback=LOOKBACK, max_predictions=200):
    """Generate predictions for the entire dataset using batch processing."""
    if 'Close' not in data.columns:
        raise ValueError("'Close' column not found in data")
    
    if len(data) < lookback + 1:
        raise ValueError(f"Insufficient data: need at least {lookback + 1} days, got {len(data)}")
    
    prices = data['Close'].values.reshape(-1, 1)
    scaled_prices = scaler.transform(prices)
    
    # Limit predictions for performance
    start_idx = max(lookback, len(scaled_prices) - max_predictions)
    
    sequences = []
    actual_values = []
    
    for i in range(start_idx, len(scaled_prices)):
        sequence = scaled_prices[i-lookback:i]
        sequences.append(sequence)
        actual_values.append(prices[i][0])
    
    if len(sequences) == 0:
        raise ValueError("No predictions generated.")
    
    X_batch = np.array(sequences).reshape(len(sequences), lookback, 1)
    predictions_scaled = model.predict(X_batch, verbose=0, batch_size=64)
    predictions = scaler.inverse_transform(predictions_scaled).flatten()
    
    return np.array(predictions), np.array(actual_values)

def calculate_metrics(actual, predicted):
    """Calculate accuracy and precision metrics."""
    r2 = r2_score(actual, predicted)
    accuracy = max(0, r2 * 100)
    
    mean_actual = np.mean(actual) if len(actual) > 0 else 0

    if mean_actual != 0:
        cv = np.std(predicted - actual) / mean_actual
        precision = max(0, (1 - cv) * 100)
    else:
        precision = 0
    
    rmse_value = np.sqrt(mean_squared_error(actual, predicted))
    # RMSE as percentage of average actual price
    if mean_actual != 0:
        rmse_pct = (rmse_value / mean_actual) * 100
    else:
        rmse_pct = 0

    mae = mean_absolute_error(actual, predicted)
    mape = np.mean(np.abs((actual - predicted) / actual)) * 100
    
    return {
        'accuracy': round(accuracy, 2),
        'precision': round(precision, 2),
        'rmse': round(rmse_pct, 2),   # now percentage
        'mae': round(mae, 2),
        'mape': round(mape, 2)
    }

def predict_next_day(model, scaler, data, lookback=LOOKBACK):
    """Predict the next day's closing price."""
    if 'Close' not in data.columns:
        raise ValueError("'Close' column not found in data")
    
    if len(data) < lookback:
        raise ValueError(f"Insufficient data: need at least {lookback} days")
    
    prices = data['Close'].values.reshape(-1, 1)
    scaled_prices = scaler.transform(prices)
    last_sequence = scaled_prices[-lookback:].reshape(1, lookback, 1)
    
    pred_scaled = model.predict(last_sequence, verbose=0)
    pred_actual = scaler.inverse_transform(pred_scaled)[0][0]
    
    return round(pred_actual, 2)

def generate_graph(actual, predicted, dates, stock_name, max_points=200):
    """Generate actual vs predicted graph and return as base64 string."""
    try:
        min_len = min(len(actual), len(predicted), len(dates))
        if min_len == 0:
            raise ValueError("No data to plot")
        
        actual = actual[:min_len]
        predicted = predicted[:min_len]
        dates = dates[:min_len]
        
        if len(actual) > max_points:
            step = max(1, len(actual) // max_points)
            actual = actual[::step]
            predicted = predicted[::step]
            dates = dates[::step]
        
        plt.figure(figsize=(12, 6), dpi=80)
        plt.plot(dates, actual, label='Actual', color='#2563eb', linewidth=2)
        plt.plot(dates, predicted, label='Predicted', color='#dc2626', linewidth=2, alpha=0.8)
        
        plt.title(f'{stock_name.upper()} - Actual vs Predicted Stock Prices', 
                  fontsize=16, fontweight='bold', pad=20)
        plt.xlabel('Date', fontsize=12)
        plt.ylabel('Price (₹)', fontsize=12)
        plt.legend(loc='best', fontsize=11)
        plt.grid(True, alpha=0.3)
        plt.xticks(rotation=45)
        plt.tight_layout()
        
        buffer = io.BytesIO()
        plt.savefig(buffer, format='png', dpi=80, bbox_inches='tight', facecolor='white')
        buffer.seek(0)
        image_base64 = base64.b64encode(buffer.read()).decode('utf-8')
        buffer.close()
        plt.close('all')
        
        return image_base64
    except Exception as e:
        print(f"Error generating graph: {str(e)}")
        return ""

def get_chart_data(data, predictions, actual_values):
    """Get chart data for interactive graph (all predictions, not just 30 days)."""
    if len(predictions) == 0 or len(actual_values) == 0:
        raise ValueError("No predictions available")
    
    n_predictions = len(predictions)
    
    if 'Date' in data.columns:
        dates = pd.to_datetime(data['Date'].values)
        dates = dates[-n_predictions:]
    else:
        dates = pd.date_range(end=pd.Timestamp.now(), periods=n_predictions, freq='D')
    
    if len(dates) != len(predictions):
        dates = pd.date_range(end=pd.Timestamp.now(), periods=len(predictions), freq='D')
    
    formatted_dates = [d.strftime('%Y-%m-%d') if isinstance(d, pd.Timestamp) else str(d) for d in dates]
    
    return {
        'dates': formatted_dates,
        'actual': [round(float(v), 2) for v in actual_values],
        'predicted': [round(float(v), 2) for v in predictions]
    }

def get_last_30_days(data, predictions, actual_values):
    """Get last 30 days of actual and predicted values."""
    chart_data = get_chart_data(data, predictions, actual_values)
    
    n_days = min(30, len(chart_data['dates']))
    
    return {
        'dates': chart_data['dates'][-n_days:],
        'actual': chart_data['actual'][-n_days:],
        'predicted': chart_data['predicted'][-n_days:]
    }

def get_stock_news_and_sentiment(stock_name):
    """Fetch news and perform sentiment analysis for a stock."""
    try:
        import yfinance as yf
        from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
        
        # Map stock names to Yahoo Finance symbols
        stock_symbols = {
            'reliance': 'RELIANCE.NS',
            'tcs': 'TCS.NS',
            'hdfcbank': 'HDFCBANK.NS',
            'icicibank': 'ICICIBANK.NS',
            'hindunilvr': 'HINDUNILVR.NS',
            'infy': 'INFY.NS',
            'hdfc': 'HDFC.NS',
            'itc': 'ITC.NS',
            'sbin': 'SBIN.NS',
            'bhartiartl': 'BHARTIARTL.NS',
            'kotakbank': 'KOTAKBANK.NS',
            'lt': 'LT.NS',
            'axisbank': 'AXISBANK.NS',
            'asianpaint': 'ASIANPAINT.NS',
            'maruti': 'MARUTI.NS',
            'titan': 'TITAN.NS',
            'ultracemco': 'ULTRACEMCO.NS',
            'sunpharma': 'SUNPHARMA.NS',
            'nestleind': 'NESTLEIND.NS',
            'powergrid': 'POWERGRID.NS',
            'ntpc': 'NTPC.NS',
            'wipro': 'WIPRO.NS',
            'ongc': 'ONGC.NS',
            'techm': 'TECHM.NS',
            'jswsteel': 'JSWSTEEL.NS',
            'hcltech': 'HCLTECH.NS',
            'tatamotors': 'TATAMOTORS.NS',
            'bajfinance': 'BAJFINANCE.NS',
            'indusindbk': 'INDUSINDBK.NS',
            'tatasteel': 'TATASTEEL.NS',
            'grasim': 'GRASIM.NS',
            'adanient': 'ADANIENT.NS',
            'divislab': 'DIVISLAB.NS',
            'bajajfinsv': 'BAJAJFINSV.NS',
            'cipla': 'CIPLA.NS',
            'sbilife': 'SBILIFE.NS',
            'hdfclife': 'HDFCLIFE.NS',
            'drreddy': 'DRREDDY.NS',
            'eichermot': 'EICHERMOT.NS',
            'heromotoco': 'HEROMOTOCO.NS',
            'bpcl': 'BPCL.NS',
            'adaniports': 'ADANIPORTS.NS',
            'coalindia': 'COALINDIA.NS',
            'm&m': 'M&M.NS',
            'tataconsum': 'TATACONSUM.NS',
            'apollohosp': 'APOLLOHOSP.NS',
            'britannia': 'BRITANNIA.NS',
            'hindalco': 'HINDALCO.NS',
            'marico': 'MARICO.NS',
            'nykaa': 'NYKAA.NS',
            'vedl': 'VEDL.NS',
            'pidilitind': 'PIDILITIND.NS',
            'godrejcp': 'GODREJCP.NS',
            'dabur': 'DABUR.NS'
        }
        
        symbol = stock_symbols.get(stock_name.lower())
        if not symbol:
            return None
        
        ticker = yf.Ticker(symbol)
        news = ticker.news
        
        if not news or len(news) == 0:
            return {
                'top_news': [],
                'sentiment_score': 0.0,
                'sentiment_label': 'Neutral',
                'total_news': 0
            }
        
        # Initialize sentiment analyzer
        analyzer = SentimentIntensityAnalyzer()
        
        # Get top 5 news
        top_5_news = news[:5]
        news_list = []
        sentiment_scores = []
        
        for article in top_5_news:
            title = article.get('title', '')
            link = article.get('link', '')
            publisher = article.get('publisher', 'Unknown')
            pub_date = article.get('providerPublishTime', None)
            
            # Perform sentiment analysis
            sentiment = analyzer.polarity_scores(title)
            compound_score = sentiment['compound']
            sentiment_scores.append(compound_score)
            
            # Determine sentiment label
            if compound_score >= 0.05:
                sentiment_label = 'Positive'
            elif compound_score <= -0.05:
                sentiment_label = 'Negative'
            else:
                sentiment_label = 'Neutral'
            
            news_list.append({
                'title': title,
                'link': link,
                'publisher': publisher,
                'date': pd.Timestamp.fromtimestamp(pub_date).strftime('%Y-%m-%d') if pub_date else 'N/A',
                'sentiment_score': round(compound_score, 3),
                'sentiment_label': sentiment_label
            })
        
        # Calculate overall sentiment
        avg_sentiment = sum(sentiment_scores) / len(sentiment_scores) if sentiment_scores else 0.0
        
        if avg_sentiment >= 0.05:
            overall_sentiment = 'Positive'
        elif avg_sentiment <= -0.05:
            overall_sentiment = 'Negative'
        else:
            overall_sentiment = 'Neutral'
        
        return {
            'top_news': news_list,
            'sentiment_score': round(avg_sentiment, 3),
            'sentiment_label': overall_sentiment,
            'total_news': len(news)
        }
    except Exception as e:
        print(f"Error fetching news/sentiment for {stock_name}: {str(e)}")
        return None

def get_stock_fundamentals(stock_name):
    """Fetch stock fundamentals from Yahoo Finance."""
    try:
        import yfinance as yf
        
        # Map stock names to Yahoo Finance symbols
        stock_symbols = {
            'reliance': 'RELIANCE.NS',
            'tcs': 'TCS.NS',
            'hdfcbank': 'HDFCBANK.NS',
            'icicibank': 'ICICIBANK.NS',
            'hindunilvr': 'HINDUNILVR.NS',
            'infy': 'INFY.NS',
            'hdfc': 'HDFC.NS',
            'itc': 'ITC.NS',
            'sbin': 'SBIN.NS',
            'bhartiartl': 'BHARTIARTL.NS',
            'kotakbank': 'KOTAKBANK.NS',
            'lt': 'LT.NS',
            'axisbank': 'AXISBANK.NS',
            'asianpaint': 'ASIANPAINT.NS',
            'maruti': 'MARUTI.NS',
            'titan': 'TITAN.NS',
            'ultracemco': 'ULTRACEMCO.NS',
            'sunpharma': 'SUNPHARMA.NS',
            'nestleind': 'NESTLEIND.NS',
            'powergrid': 'POWERGRID.NS',
            'ntpc': 'NTPC.NS',
            'wipro': 'WIPRO.NS',
            'ongc': 'ONGC.NS',
            'techm': 'TECHM.NS',
            'jswsteel': 'JSWSTEEL.NS',
            'hcltech': 'HCLTECH.NS',
            'tatamotors': 'TATAMOTORS.NS',
            'bajfinance': 'BAJFINANCE.NS',
            'indusindbk': 'INDUSINDBK.NS',
            'tatasteel': 'TATASTEEL.NS',
            'grasim': 'GRASIM.NS',
            'adanient': 'ADANIENT.NS',
            'divislab': 'DIVISLAB.NS',
            'bajajfinsv': 'BAJAJFINSV.NS',
            'cipla': 'CIPLA.NS',
            'sbilife': 'SBILIFE.NS',
            'hdfclife': 'HDFCLIFE.NS',
            'drreddy': 'DRREDDY.NS',
            'eichermot': 'EICHERMOT.NS',
            'heromotoco': 'HEROMOTOCO.NS',
            'bpcl': 'BPCL.NS',
            'adaniports': 'ADANIPORTS.NS',
            'coalindia': 'COALINDIA.NS',
            'm&m': 'M&M.NS',
            'tataconsum': 'TATACONSUM.NS',
            'apollohosp': 'APOLLOHOSP.NS',
            'britannia': 'BRITANNIA.NS',
            'hindalco': 'HINDALCO.NS',
            'marico': 'MARICO.NS',
            'nykaa': 'NYKAA.NS',
            'vedl': 'VEDL.NS',
            'pidilitind': 'PIDILITIND.NS',
            'godrejcp': 'GODREJCP.NS',
            'dabur': 'DABUR.NS'
        }
        
        symbol = stock_symbols.get(stock_name.lower())
        if not symbol:
            return None
        
        ticker = yf.Ticker(symbol)
        info = ticker.info
        
        # Get financials (last 1 year)
        financials = ticker.financials
        income_stmt = ticker.income_stmt
        
        # Extract key metrics
        market_cap = info.get('marketCap', 0)
        if market_cap:
            if market_cap >= 1e12:
                market_cap_str = f"₹{market_cap/1e12:.2f}T"
            elif market_cap >= 1e9:
                market_cap_str = f"₹{market_cap/1e9:.2f}B"
            elif market_cap >= 1e6:
                market_cap_str = f"₹{market_cap/1e6:.2f}M"
            else:
                market_cap_str = f"₹{market_cap:.2f}"
        else:
            market_cap_str = "N/A"
        
        # Get last year financial data
        financial_data = {}
        try:
            if not financials.empty and len(financials.columns) > 0:
                latest_year = financials.columns[0]
                try:
                    if 'Total Revenue' in financials.index:
                        financial_data['total_revenue'] = float(financials.loc['Total Revenue', latest_year])
                except:
                    pass
                try:
                    if 'Net Income' in financials.index:
                        financial_data['net_income'] = float(financials.loc['Net Income', latest_year])
                except:
                    pass
                try:
                    if 'Total Assets' in financials.index:
                        financial_data['total_assets'] = float(financials.loc['Total Assets', latest_year])
                except:
                    pass
                financial_data['year'] = str(latest_year)[:4] if latest_year else None
        except:
            pass
        
        try:
            if not income_stmt.empty and len(income_stmt.columns) > 0:
                latest_year = income_stmt.columns[0]
                try:
                    if 'total_revenue' not in financial_data or financial_data.get('total_revenue') is None:
                        if 'Total Revenue' in income_stmt.index:
                            financial_data['total_revenue'] = float(income_stmt.loc['Total Revenue', latest_year])
                except:
                    pass
                try:
                    if 'net_income' not in financial_data or financial_data.get('net_income') is None:
                        if 'Net Income' in income_stmt.index:
                            financial_data['net_income'] = float(income_stmt.loc['Net Income', latest_year])
                except:
                    pass
        except:
            pass
        
        return {
            'market_cap': market_cap_str,
            'market_cap_raw': float(market_cap) if market_cap else None,
            'current_price': info.get('currentPrice', None),
            'pe_ratio': info.get('trailingPE', None),
            'pb_ratio': info.get('priceToBook', None),
            'dividend_yield': info.get('dividendYield', None),
            '52_week_high': info.get('fiftyTwoWeekHigh', None),
            '52_week_low': info.get('fiftyTwoWeekLow', None),
            'volume': info.get('volume', None),
            'avg_volume': info.get('averageVolume', None),
            'financials': financial_data if financial_data else None,
            'sector': info.get('sector', 'N/A'),
            'industry': info.get('industry', 'N/A')
        }
    except Exception as e:
        print(f"Error fetching fundamentals for {stock_name}: {str(e)}")
        return None

