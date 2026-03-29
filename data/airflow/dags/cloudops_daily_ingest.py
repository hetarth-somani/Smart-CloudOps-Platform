from airflow import DAG
from airflow.operators.python_operator import PythonOperator
from datetime import datetime, timedelta

default_args = {
    'owner': 'cloudops',
    'depends_on_past': False,
    'start_date': datetime(2026, 4, 1),
    'email_on_failure': True,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

dag = DAG(
    'cloudops_daily_ingest',
    default_args=default_args,
    description='Daily ingestion of cross-cloud cost data for data pipeline',
    schedule_interval=timedelta(days=1),
)

def extract_aws_cost():
    print("Extracting AWS Cost Data into ClickHouse mapping...")
    
def extract_azure_cost():
    print("Extracting Azure Cost Data into ClickHouse mapping...")
    
def run_dbt_normalization():
    print("Running dbt to normalize cloud schemas into unified views...")

t1 = PythonOperator(task_id='extract_aws', python_callable=extract_aws_cost, dag=dag)
t2 = PythonOperator(task_id='extract_azure', python_callable=extract_azure_cost, dag=dag)
t3 = PythonOperator(task_id='normalize_dbt', python_callable=run_dbt_normalization, dag=dag)

[t1, t2] >> t3
