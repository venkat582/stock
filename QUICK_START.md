# Quick Start Guide

## 🚀 Setup Instructions

### Step 1: Backend Setup

```bash
cd backend
pip install -r requirements.txt
```

### Step 2: Fetch Stock Data (Last 5 Years)

```bash
python fetch_data.py
```

This will download CSV files for all 50 Nifty 50 stocks to the `data/` directory.
**Time**: 5-10 minutes (depends on internet speed)

### Step 3: Train Models (50 Epochs)

```bash
python train_models.py
```

This will train LSTM models for all 50 stocks with 50 epochs each.
**Time**: 30-60 minutes (depends on your system)

### Step 4: Start Backend Server

```bash
python api.py
```

Backend will run on: `http://localhost:8000`

### Step 5: Frontend Setup

Open a new terminal:

```bash
cd frontend
npm install
```

Create `.env.local` file:
```
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### Step 6: Start Frontend

```bash
npm run dev
```

Frontend will run on: `http://localhost:3000`

## ✅ What You Get

- **50 Nifty 50 Stocks** with predictions
- **LSTM Models** trained with 50 epochs
- **Next-day predictions** for each stock
- **Accuracy & Precision** metrics
- **Interactive charts** (Actual vs Predicted)
- **Last 30 days** performance table
- **Modern UI** with TailwindCSS

## 📋 Project Structure

```
backend/
├── data/           # CSV files (after fetch_data.py)
├── models/         # .h5 model files (after train_models.py)
├── scalers/        # .pkl scaler files (after train_models.py)
├── fetch_data.py   # Download stock data
├── train_models.py # Train LSTM models
├── api.py          # FastAPI server
└── utils.py        # Helper functions

frontend/
├── pages/
│   ├── index.jsx        # Home page (50 stock buttons)
│   └── stock/[name].jsx # Stock details page
└── styles/
    └── globals.css      # TailwindCSS styles
```

## 🎯 Usage Flow

1. **Fetch Data** → Download 5 years of stock data
2. **Train Models** → Train LSTM models (one-time, 50 epochs)
3. **Start Backend** → Run FastAPI server
4. **Start Frontend** → Run Next.js app
5. **Browse Stocks** → Click any stock to see predictions

## ⚠️ Important Notes

- **Training is one-time**: Models are saved and reused
- **Training takes time**: 30-60 minutes for all 50 stocks
- **Data source**: Yahoo Finance (free, rate-limited)
- **Models**: LSTM with 50 epochs as specified

## 🐛 Troubleshooting

**No stocks showing?** → Run `train_models.py` first  
**API connection error?** → Make sure backend is running on port 8000  
**Training fails?** → Check internet connection for data download  

Enjoy your stock prediction system! 🎉

