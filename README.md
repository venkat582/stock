# Stock Price Prediction System

A complete full-stack application for predicting stock prices using LSTM neural networks. This system supports 50 Nifty 50 stocks with data from Yahoo Finance.

## Features

- 🎯 **50 Nifty 50 Stocks** - Comprehensive coverage of major Indian stocks
- 🤖 **LSTM Neural Networks** - Advanced deep learning models for predictions
- 📊 **Real-time Predictions** - Next-day price forecasting
- 📈 **Visual Analytics** - Interactive charts and graphs
- 📉 **Performance Metrics** - Accuracy, Precision, RMSE, MAE, MAPE
- 🎨 **Modern UI** - Beautiful, responsive design with TailwindCSS

## Project Structure

```
stock8/
├── backend/
│   ├── data/              # Stock CSV files
│   ├── models/            # Trained LSTM models
│   ├── scalers/           # Data scalers
│   ├── fetch_data.py      # Fetch data from Yahoo Finance
│   ├── train_models.py    # Train LSTM models (50 epochs)
│   ├── api.py             # FastAPI backend
│   ├── utils.py           # Utility functions
│   └── requirements.txt   # Python dependencies
│
└── frontend/
    ├── pages/
    │   ├── index.jsx      # Home page
    │   └── stock/[name].jsx # Stock details page
    ├── styles/
    │   └── globals.css    # Global styles
    ├── package.json       # Node dependencies
    └── tailwind.config.js # Tailwind configuration
```

## Quick Start

### Backend Setup

1. Navigate to backend directory:
```bash
cd backend
```

2. Install Python dependencies:
```bash
pip install -r requirements.txt
```

3. Fetch stock data (last 5 years):
```bash
python fetch_data.py
```

4. Train the models (one-time, 50 epochs):
```bash
python train_models.py
```

5. Start the API server:
```bash
python api.py
```

The API will be available at `http://localhost:8000`

### Frontend Setup

1. Navigate to frontend directory:
```bash
cd frontend
```

2. Install Node dependencies:
```bash
npm install
```

3. Create `.env.local` file:
```
NEXT_PUBLIC_API_URL=http://localhost:8000
```

4. Start the development server:
```bash
npm run dev
```

The frontend will be available at `http://localhost:3000`

## Usage

1. **Home Page**: View all 50 available stocks and select one to analyze
2. **Stock Details Page**: View predictions, metrics, charts, and last 30 days performance

## API Endpoints

- `GET /stocks` - Get list of all available stocks
- `GET /predict/{stock_name}` - Get predictions for a specific stock
- `GET /health` - Health check endpoint

## Technologies Used

### Backend
- FastAPI - Modern Python web framework
- TensorFlow/Keras - Deep learning framework
- LSTM - Long Short-Term Memory neural networks
- Yahoo Finance API - Stock data source
- scikit-learn - Data preprocessing and metrics

### Frontend
- Next.js - React framework
- TailwindCSS - Utility-first CSS framework
- Axios - HTTP client

## Model Details

- **Architecture**: LSTM (Long Short-Term Memory)
- **Lookback Period**: 60 days
- **Epochs**: 50 (as specified)
- **Features**: Close price prediction
- **Training**: One-time training, models saved for reuse
- **Metrics**: R² Score (Accuracy), Precision, RMSE, MAE, MAPE

## Notes

- Models are trained once and saved in the `models/` directory
- Data is fetched from Yahoo Finance for the last 5 years
- The system supports 50 Nifty 50 stocks
- All predictions are based on historical data patterns

## License

This project is for educational purposes.

