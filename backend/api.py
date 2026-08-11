"""
FastAPI backend for stock price prediction.
"""
import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional, Dict
import glob
import pandas as pd
import warnings
warnings.filterwarnings('ignore')

from utils import (
    load_model_and_scaler,
    load_stock_data,
    generate_predictions,
    calculate_metrics,
    predict_next_day,
    generate_graph,
    get_last_30_days,
    get_chart_data,
    get_stock_fundamentals,
    get_stock_news_and_sentiment,
    LOOKBACK
)

app = FastAPI(title="Stock Price Prediction API")

# Model cache
_model_cache = {}
_scaler_cache = {}

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class StockResponse(BaseModel):
    stock_name: str
    graph_image: str
    chart_data: Dict  # For interactive chart
    last_30_days: Dict
    next_day_prediction: float
    accuracy: float
    precision: float
    fundamentals: Optional[Dict] = None
    news_sentiment: Optional[Dict] = None
    rmse: Optional[float] = None
    mae: Optional[float] = None
    mape: Optional[float] = None

@app.get("/")
def root():
    return {
        "message": "Stock Price Prediction API",
        "version": "1.0.0",
        "endpoints": {
            "/stocks": "Get list of available stocks",
            "/predict/{stock_name}": "Get predictions for a stock"
        }
    }

@app.get("/stocks")
def get_stocks():
    try:
        csv_files = glob.glob('data/*.csv')
        stocks = []
        for csv_file in csv_files:
            stock_name = os.path.splitext(os.path.basename(csv_file))[0]
            model_path = f'models/{stock_name.lower()}_model.h5'
            if os.path.exists(model_path):
                stocks.append(stock_name.upper())
        return {"stocks": sorted(stocks), "count": len(stocks)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@app.get("/predict/{stock_name}")
def predict_stock(stock_name: str):
    """Get predictions for a specific stock."""
    try:
        stock_name_lower = stock_name.lower()
        
        model_path = f'models/{stock_name_lower}_model.h5'
        data_path = f'data/{stock_name_lower}.csv'
        
        if not os.path.exists(model_path):
            raise HTTPException(status_code=404, detail=f"Model not found for {stock_name}")
        if not os.path.exists(data_path):
            raise HTTPException(status_code=404, detail=f"Data not found for {stock_name}")
        
        # Load model (with cache)
        if stock_name_lower not in _model_cache:
            model, scaler = load_model_and_scaler(stock_name_lower)
            _model_cache[stock_name_lower] = model
            _scaler_cache[stock_name_lower] = scaler
        else:
            model = _model_cache[stock_name_lower]
            scaler = _scaler_cache[stock_name_lower]
        
        # Load data
        data = load_stock_data(stock_name_lower)
        
        # Generate predictions
        predictions, actual_values = generate_predictions(model, scaler, data, max_predictions=200)
        
        # Calculate metrics
        metrics = calculate_metrics(actual_values, predictions)
        
        # Predict next day
        next_day_pred = predict_next_day(model, scaler, data)
        
        # Get last 30 days
        last_30 = get_last_30_days(data, predictions, actual_values)
        
        # Get chart data for interactive graph
        chart_data = get_chart_data(data, predictions, actual_values)
        
        # Generate graph (static fallback)
        n_predictions = len(predictions)
        if 'Date' in data.columns:
            dates = pd.to_datetime(data['Date'].values)
            dates = dates[-n_predictions:]
        else:
            dates = pd.date_range(end=pd.Timestamp.now(), periods=n_predictions, freq='D')
        
        if len(dates) != len(predictions):
            dates = pd.date_range(end=pd.Timestamp.now(), periods=len(predictions), freq='D')
        
        graph_image = generate_graph(actual_values, predictions, dates, stock_name, max_points=200)
        
        # Get fundamentals
        fundamentals = get_stock_fundamentals(stock_name_lower)
        
        # Get news and sentiment
        news_sentiment = get_stock_news_and_sentiment(stock_name_lower)
        
        response_data = {
            "stock_name": stock_name.upper(),
            "graph_image": graph_image,
            "chart_data": chart_data,
            "last_30_days": last_30,
            "next_day_prediction": float(next_day_pred),
            "accuracy": float(metrics['accuracy']),
            "precision": float(metrics['precision']),
            "fundamentals": fundamentals,
            "news_sentiment": news_sentiment,
            "rmse": float(metrics['rmse']) if metrics['rmse'] else None,
            "mae": float(metrics['mae']) if metrics['mae'] else None,
            "mape": float(metrics['mape']) if metrics['mape'] else None
        }
        
        return JSONResponse(content=response_data)
        
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        print(f"ERROR [{stock_name}]: {str(e)}")
        print(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@app.get("/health")
def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

