# Stock Price Prediction Backend

FastAPI backend for stock price prediction using LSTM neural networks.

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Fetch stock data (Nifty 50 stocks, last 5 years):
```bash
cd backend
python fetch_data.py
```

3. Train models (one-time training):
```bash
python train_models.py
```

4. Start the FastAPI server:
```bash
python api.py
```

Or using uvicorn:
```bash
uvicorn api:app --reload --host 0.0.0.0 --port 8000
```

## API Endpoints

- `GET /` - API information
- `GET /stocks` - List all available stocks
- `GET /predict/{stock_name}` - Get predictions for a stock
- `GET /health` - Health check

## Project Structure

```
backend/
├── data/           # Stock CSV files
├── models/         # Trained LSTM models (.h5)
├── scalers/        # Scaler files (.pkl)
├── fetch_data.py   # Data fetching script
├── train_models.py # Model training script
├── api.py          # FastAPI application
└── utils.py        # Utility functions
```

## Notes

- Models are trained once and saved for reuse
- Data is fetched from Yahoo Finance
- Uses LSTM neural networks for predictions
- Supports 50 Nifty 50 stocks

