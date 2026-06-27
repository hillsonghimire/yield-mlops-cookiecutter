from pathlib import Path

import pandas as pd
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
import mlflow

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / 'data'

mlflow.set_tracking_uri(f"sqlite:///{PROJECT_ROOT / 'mlflow.db'}")

def evaluate_model():
    test_data = pd.read_csv(DATA_DIR / 'processed' / 'test_data.csv')

    # Split test data into features and target
    X_test = test_data[['temperature', 'precipitation', 'temperature_mean_7d', 'precipitation_sum_7d']]
    y_test = test_data['yield']

    mlflow.set_experiment('crop_yield_prediction')
    runs = mlflow.search_runs(order_by=['start_time DESC'], max_results=1)
    if runs.empty:
        raise RuntimeError("No MLflow runs found for experiment 'crop_yield_prediction'")
    run_id = runs.iloc[0]['run_id']

    # Load the trained model
    model = mlflow.sklearn.load_model(f'runs:/{run_id}/model')

    # Make predictions on test data
    y_pred = model.predict(X_test)

    # Calculate evaluation metrics
    mse = mean_squared_error(y_test, y_pred)
    mae = mean_absolute_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)

    # Log evaluation metrics back onto the training run
    with mlflow.start_run(run_id=run_id):
        mlflow.log_metric('mse', mse)
        mlflow.log_metric('mae', mae)
        mlflow.log_metric('r2', r2)

if __name__ == '__main__':
    evaluate_model()