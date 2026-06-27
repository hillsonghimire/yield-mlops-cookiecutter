from pathlib import Path

import pandas as pd
import numpy as np
from datetime import datetime, timedelta

DATA_DIR = Path(__file__).resolve().parents[2] / 'data'

def generate_data(start_date, end_date):
    dates = pd.date_range(start=start_date, end=end_date, freq='D')
    temperature = np.random.normal(loc=25, scale=5, size=len(dates))
    precipitation = np.random.gamma(shape=2, scale=10, size=len(dates))
    
    weather_data = pd.DataFrame({
        'date': dates,
        'temperature': temperature,
        'precipitation': precipitation
    })
    
    # Simulate yield data based on weather conditions
    yield_data = pd.DataFrame({
        'date': dates,
        'yield': 10 * temperature - 0.5 * precipitation + np.random.normal(loc=0, scale=2, size=len(dates))
    })

    weather_data.to_csv(DATA_DIR / 'raw' / 'weather_data.csv', index=False)
    yield_data.to_csv(DATA_DIR / 'raw' / 'yield_data.csv', index=False)

    return weather_data, yield_data

if __name__ == '__main__':
    generate_data(datetime(2023, 1, 1), datetime(2023, 12, 31))