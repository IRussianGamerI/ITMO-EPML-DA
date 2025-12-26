from datetime import datetime, timedelta

from airflow.models.dag import DAG
from airflow.providers.standard.operators.bash import BashOperator

# Путь к корню проекта
PROJECT_ROOT = "/Users/bitcoin/ITMO/EPML_DA"

default_args = {
    "owner": "airflow",
    "depends_on_past": False,
    "start_date": datetime(2023, 1, 1),
    "email_on_failure": False,
    "email_on_retry": False,
    "retries": 1,
    "retry_delay": timedelta(minutes=5),
}

with DAG(
    "heart_disease_ml_pipeline",
    default_args=default_args,
    description="ML Pipeline for Heart Disease Classification using Hydra",
    schedule=None,
    catchup=False,
    tags=["ml", "hydra"],
) as dag:
    # 1. Download Data
    download_task = BashOperator(
        task_id="download_data",
        bash_command=f"cd {PROJECT_ROOT} && uv run python scripts/download_data.py --output data/raw/heart.csv",
    )

    # 2. Preprocess Data with Hydra
    preprocess_task = BashOperator(
        task_id="preprocess_data",
        bash_command=f"cd {PROJECT_ROOT} && uv run python scripts/preprocess_data.py preprocess.test_size=0.2",
    )

    # 3. Train Model with Hydra (Random Forest as example)
    train_rf_task = BashOperator(
        task_id="train_random_forest",
        bash_command=f"cd {PROJECT_ROOT} && uv run python scripts/train_model.py model=rf",
    )

    # 4. Train Model with Hydra (Logistic Regression as example)
    train_lr_task = BashOperator(
        task_id="train_logistic_regression",
        bash_command=f"cd {PROJECT_ROOT} && uv run python scripts/train_model.py model=lr",
    )

    # Определение зависимостей
    download_task >> preprocess_task
    preprocess_task >> [train_rf_task, train_lr_task]
