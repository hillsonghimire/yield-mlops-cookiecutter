from pathlib import Path

import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
import mlflow

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / 'data'

mlflow.set_tracking_uri(f"sqlite:///{PROJECT_ROOT / 'mlflow.db'}")

def train_model():
    data = pd.read_csv(DATA_DIR / 'processed' / 'processed_data.csv')

    # Split data into features and target
    X = data[['temperature', 'precipitation', 'temperature_mean_7d', 'precipitation_sum_7d']]
    y = data['yield']

    # Split data into train and test sets
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # Set MLflow experiment
    mlflow.set_experiment('crop_yield_prediction')
    
    with mlflow.start_run():
        # Train Random Forest model
        rf_model = RandomForestRegressor(n_estimators=100, random_state=42)
        rf_model.fit(X_train, y_train)
        
        # Log model and parameters
        mlflow.log_param('model', 'Random Forest')
        mlflow.log_param('n_estimators', 100)
        mlflow.sklearn.log_model(rf_model, 'model')
        
        # Save test data
        test_data = pd.concat([X_test, y_test], axis=1)
        test_data.to_csv(DATA_DIR / 'processed' / 'test_data.csv', index=False)

if __name__ == '__main__':
    train_model()