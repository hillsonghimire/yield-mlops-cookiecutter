from pathlib import Path

import pandas as pd
import mlflow

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / 'data'

mlflow.set_tracking_uri(f"sqlite:///{PROJECT_ROOT / 'mlflow.db'}")

def make_predictions():
    data = pd.read_csv(DATA_DIR / 'processed' / 'test_data.csv')
    X = data[['temperature', 'precipitation', 'temperature_mean_7d', 'precipitation_sum_7d']]

    mlflow.set_experiment('crop_yield_prediction')
    runs = mlflow.search_runs(order_by=['start_time DESC'], max_results=1)
    if runs.empty:
        raise RuntimeError("No MLflow runs found for experiment 'crop_yield_prediction'")
    run_id = runs.iloc[0]['run_id']

    model = mlflow.sklearn.load_model(f'runs:/{run_id}/model')
    predictions = data.copy()
    predictions['predicted_yield'] = model.predict(X)
    predictions.to_csv(DATA_DIR / 'processed' / 'predictions.csv', index=False)

if __name__ == '__main__':
    make_predictions()
