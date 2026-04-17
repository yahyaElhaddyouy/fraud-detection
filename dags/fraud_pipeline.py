from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import sys
sys.path.insert(0, '/opt/airflow')

from src.preprocess import load_data, engineer_features, split_and_resample
from src.train import train

default_args = {
    'owner': 'you',
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

def ingest_task():
    df = load_data('/opt/airflow/data/creditcard.csv')
    print(f"Ingested {len(df)} rows")

def preprocess_task():
    from src.preprocess import load_data, engineer_features
    df = load_data('/opt/airflow/data/creditcard.csv')
    df = engineer_features(df)
    print(f"Features engineered: {df.shape}")

def train_task():
    import mlflow
    mlflow.set_tracking_uri('http://host.docker.internal:5000')
    train('/opt/airflow/data/creditcard.csv')

with DAG(
    dag_id='fraud_detection_pipeline',
    default_args=default_args,
    start_date=datetime(2024, 1, 1),
    schedule_interval='@weekly',
    catchup=False,
    description='Fraud detection retraining pipeline',
) as dag:

    ingest = PythonOperator(
        task_id='ingest',
        python_callable=ingest_task,
    )

    preprocess = PythonOperator(
        task_id='preprocess',
        python_callable=preprocess_task,
    )

    train_op = PythonOperator(
        task_id='train',
        python_callable=train_task,
    )

    ingest >> preprocess >> train_op