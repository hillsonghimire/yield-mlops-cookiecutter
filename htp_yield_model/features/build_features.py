from pathlib import Path

import pandas as pd

DATA_DIR = Path(__file__).resolve().parents[2] / 'data'

def build_features():
    weather_data = pd.read_csv(DATA_DIR / 'raw' / 'weather_data.csv')
    yield_data = pd.read_csv(DATA_DIR / 'raw' / 'yield_data.csv')

    # Perform feature engineering
    weather_data['temperature_mean_7d'] = weather_data['temperature'].rolling(window=7).mean()
    weather_data['precipitation_sum_7d'] = weather_data['precipitation'].rolling(window=7).sum()

    # Merge weather and yield data
    merged_data = pd.merge(weather_data, yield_data, on='date')

    # Save processed data
    merged_data.to_csv(DATA_DIR / 'processed' / 'processed_data.csv', index=False)

if __name__ == '__main__':
    build_features()