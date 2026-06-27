from airflow import DAG
from airflow.providers.standard.operators.python import PythonOperator
from datetime import datetime, timedelta

from htp_yield_model.data.generate_weather_data import generate_data
from htp_yield_model.features.build_features import build_features
from htp_yield_model.modeling.train import train_model
from htp_yield_model.modeling.evaluate import evaluate_model
from htp_yield_model.modeling.predict import make_predictions

default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'start_date': datetime(2023, 1, 1),
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

dag = DAG(
    'daily_yield_prediction',
    default_args=default_args,
    description='Daily Crop Yield Prediction Pipeline',
    schedule=timedelta(days=1),
)

generate_data_task = PythonOperator(
    task_id='generate_data',
    python_callable=generate_data,
    op_kwargs={'start_date': datetime(2023, 1, 1), 'end_date': datetime(2023, 12, 31)},
    dag=dag,
)

build_features_task = PythonOperator(
    task_id='build_features',
    python_callable=build_features,
    dag=dag,
)

train_model_task = PythonOperator(
    task_id='train_model',
    python_callable=train_model,
    dag=dag,
)

evaluate_model_task = PythonOperator(
    task_id='evaluate_model',
    python_callable=evaluate_model,
    dag=dag,
)

make_predictions_task = PythonOperator(
    task_id='make_predictions',
    python_callable=make_predictions,
    dag=dag,
)

generate_data_task >> build_features_task >> train_model_task >> evaluate_model_task >> make_predictions_task