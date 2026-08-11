"""
Script to train LSTM models for all Nifty 50 stocks.
Train once and save models & scalers.
"""
import os
import numpy as np
import pandas as pd
from sklearn.preprocessing import MinMaxScaler
from sklearn.metrics import mean_squared_error, mean_absolute_error
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout
from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint
import pickle
import glob

# Configuration
LOOKBACK = 60  # Number of days to look back
EPOCHS = 50  # 50 epochs as requested
BATCH_SIZE = 32
TEST_SIZE = 0.2

def create_sequences(data, lookback):
    """Create sequences for LSTM training."""
    X, y = [], []
    for i in range(lookback, len(data)):
        X.append(data[i-lookback:i])
        y.append(data[i])
    return np.array(X), np.array(y)

def build_lstm_model(input_shape):
    """Build LSTM model architecture."""
    model = Sequential([
        LSTM(50, return_sequences=True, input_shape=input_shape),
        Dropout(0.2),
        LSTM(50, return_sequences=True),
        Dropout(0.2),
        LSTM(50),
        Dropout(0.2),
        Dense(1)
    ])
    
    model.compile(optimizer='adam', loss='mean_squared_error', metrics=['mae'])
    return model

def train_model_for_stock(stock_name, csv_path):
    """Train LSTM model for a single stock."""
    print(f"\n{'='*60}")
    print(f"Training model for: {stock_name.upper()}")
    print(f"{'='*60}")
    
    # Load data
    df = pd.read_csv(csv_path)
    
    if df.empty or 'Close' not in df.columns:
        print(f"Error: Invalid data for {stock_name}")
        return False
    
    # Use Close price for prediction
    prices = df['Close'].values.reshape(-1, 1)
    
    # Scale the data
    scaler = MinMaxScaler(feature_range=(0, 1))
    scaled_prices = scaler.fit_transform(prices)
    
    # Create sequences
    X, y = create_sequences(scaled_prices, LOOKBACK)
    
    if len(X) < 100:
        print(f"Error: Insufficient data for {stock_name} (need at least {LOOKBACK + 100} days)")
        return False
    
    # Split data
    split_idx = int(len(X) * (1 - TEST_SIZE))
    X_train, X_test = X[:split_idx], X[split_idx:]
    y_train, y_test = y[:split_idx], y[split_idx:]
    
    # Reshape for LSTM (samples, timesteps, features)
    X_train = X_train.reshape((X_train.shape[0], X_train.shape[1], 1))
    X_test = X_test.reshape((X_test.shape[0], X_test.shape[1], 1))
    
    print(f"Training samples: {len(X_train)}")
    print(f"Test samples: {len(X_test)}")
    
    # Build model
    model = build_lstm_model((LOOKBACK, 1))
    
    # Callbacks
    early_stopping = EarlyStopping(monitor='val_loss', patience=10, restore_best_weights=True)
    model_checkpoint = ModelCheckpoint(
        f'models/{stock_name.lower()}_model.h5',
        monitor='val_loss',
        save_best_only=True,
        verbose=1
    )
    
    # Train model
    print(f"\nTraining model for {EPOCHS} epochs...")
    history = model.fit(
        X_train, y_train,
        batch_size=BATCH_SIZE,
        epochs=EPOCHS,
        validation_data=(X_test, y_test),
        callbacks=[early_stopping, model_checkpoint],
        verbose=1
    )
    
    # Evaluate model
    train_pred = model.predict(X_train)
    test_pred = model.predict(X_test)
    
    # Inverse transform predictions
    train_pred = scaler.inverse_transform(train_pred)
    test_pred = scaler.inverse_transform(test_pred)
    y_train_actual = scaler.inverse_transform(y_train.reshape(-1, 1))
    y_test_actual = scaler.inverse_transform(y_test.reshape(-1, 1))
    
    # Calculate metrics
    train_rmse = np.sqrt(mean_squared_error(y_train_actual, train_pred))
    test_rmse = np.sqrt(mean_squared_error(y_test_actual, test_pred))
    train_mae = mean_absolute_error(y_train_actual, train_pred)
    test_mae = mean_absolute_error(y_test_actual, test_pred)
    
    print(f"\nTraining RMSE: {train_rmse:.2f}")
    print(f"Test RMSE: {test_rmse:.2f}")
    print(f"Training MAE: {train_mae:.2f}")
    print(f"Test MAE: {test_mae:.2f}")
    
    # Save scaler
    scaler_path = f'scalers/{stock_name.lower()}_scaler.pkl'
    with open(scaler_path, 'wb') as f:
        pickle.dump(scaler, f)
    
    print(f"✓ Model saved: models/{stock_name.lower()}_model.h5")
    print(f"✓ Scaler saved: {scaler_path}")
    
    return True

def main():
    """Main function to train models for all stocks."""
    # Create directories
    os.makedirs('models', exist_ok=True)
    os.makedirs('scalers', exist_ok=True)
    os.makedirs('data', exist_ok=True)
    
    # Get all CSV files
    csv_files = glob.glob('data/*.csv')
    
    if not csv_files:
        print("Error: No CSV files found in data/ directory.")
        print("Please run fetch_data.py first to download stock data.")
        return
    
    print(f"Found {len(csv_files)} stock data files")
    
    successful = 0
    failed = 0
    
    for csv_path in csv_files:
        stock_name = os.path.splitext(os.path.basename(csv_path))[0]
        
        try:
            if train_model_for_stock(stock_name, csv_path):
                successful += 1
            else:
                failed += 1
        except Exception as e:
            print(f"Error training {stock_name}: {str(e)}")
            failed += 1
    
    print(f"\n{'='*60}")
    print(f"Training complete!")
    print(f"Successful: {successful}")
    print(f"Failed: {failed}")
    print(f"{'='*60}")

if __name__ == "__main__":
    main()

