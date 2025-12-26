# HW4: Оркестрация с Apache Airflow

**Инструменты:** Apache Airflow, DVC, MLflow

---

## Обзор

Настроена оркестрация ML pipeline с использованием Apache Airflow для автоматизации и планирования задач.

## DAG Structure

```mermaid
graph LR
    A[download_data] --> B[preprocess_data]
    B --> C[train_random_forest]
    B --> D[train_logistic_regression]
    C --> E[compare_models]
    D --> E
```

## Компоненты Pipeline

### 1. Download Data
Загрузка датасета Heart Disease из UCI Repository.

### 2. Preprocess Data
- Масштабирование признаков (StandardScaler)
- Разбиение на train/test (80/20)

### 3. Train Models
Параллельное обучение двух моделей:
- Random Forest
- Logistic Regression

### 4. Compare Models
Сравнение метрик и выбор лучшей модели.

## DAG Definition

```python
from airflow import DAG
from airflow.operators.python import PythonOperator

with DAG(
    'heart_disease_ml_pipeline',
    default_args=default_args,
    schedule_interval='@daily',
    catchup=False,
) as dag:

    download_task = PythonOperator(
        task_id='download_data',
        python_callable=download_data,
    )

    preprocess_task = PythonOperator(
        task_id='preprocess_data',
        python_callable=preprocess_data,
    )

    train_rf_task = PythonOperator(
        task_id='train_random_forest',
        python_callable=train_random_forest,
    )

    train_lr_task = PythonOperator(
        task_id='train_logistic_regression',
        python_callable=train_logistic_regression,
    )

    compare_task = PythonOperator(
        task_id='compare_models',
        python_callable=compare_models,
    )

    download_task >> preprocess_task >> [train_rf_task, train_lr_task] >> compare_task
```

## Интеграция

### С DVC
- Данные версионируются через DVC
- Pipeline может использовать `dvc repro`

### С MLflow
- Каждый task логирует метрики в MLflow
- Модели сохраняются в Model Registry

## Команды

```bash
# Запуск Airflow
just airflow-up

# Остановка
just airflow-down

# Логи
just airflow-logs
```

## Web UI

Доступ к Airflow UI: http://localhost:8085

Функции:
- Просмотр графа DAG
- Мониторинг выполнения
- История запусков
- Логи каждого task

## Выводы

- Airflow обеспечивает надёжную оркестрацию
- Параллельное выполнение ускоряет pipeline
- Интеграция с MLflow позволяет отслеживать эксперименты

---

[Полный отчёт (HW4_REPORT.md)](https://github.com/IRussianGamerI/ITMO-EPML-DA/blob/main/HW4_REPORT.md)
