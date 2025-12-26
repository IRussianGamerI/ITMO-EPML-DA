# Airflow Orchestration

[Apache Airflow](https://airflow.apache.org/) используется для оркестрации ML workflow и планирования задач.

## Запуск Airflow

```bash
# Запуск webserver и scheduler
just airflow-up

# Остановка
just airflow-down

# Логи
just airflow-logs
```

Откройте http://localhost:8085 в браузере.

## Структура DAG

```
airflow/
├── dags/
│   └── heart_disease_pipeline.py
├── logs/
└── airflow.cfg
```

## Heart Disease Pipeline DAG

```python title="airflow/dags/heart_disease_pipeline.py"
from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta

default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'start_date': datetime(2024, 1, 1),
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

with DAG(
    'heart_disease_ml_pipeline',
    default_args=default_args,
    description='ML Pipeline for Heart Disease Classification',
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

    # Определение зависимостей
    download_task >> preprocess_task >> [train_rf_task, train_lr_task] >> compare_task
```

## Визуализация DAG

```mermaid
graph LR
    A[download_data] --> B[preprocess_data]
    B --> C[train_random_forest]
    B --> D[train_logistic_regression]
    C --> E[compare_models]
    D --> E
```

## Операторы

### PythonOperator

```python
from airflow.operators.python import PythonOperator

def my_task(**context):
    # Доступ к контексту выполнения
    execution_date = context['execution_date']
    return "result"

task = PythonOperator(
    task_id='my_task',
    python_callable=my_task,
    provide_context=True,
)
```

### BashOperator

```python
from airflow.operators.bash import BashOperator

task = BashOperator(
    task_id='run_dvc',
    bash_command='dvc repro',
)
```

## XComs - передача данных

```python
def push_data(**context):
    context['ti'].xcom_push(key='metrics', value={'accuracy': 0.88})

def pull_data(**context):
    metrics = context['ti'].xcom_pull(task_ids='push_task', key='metrics')
    print(f"Accuracy: {metrics['accuracy']}")
```

## Сенсоры

```python
from airflow.sensors.filesystem import FileSensor

wait_for_data = FileSensor(
    task_id='wait_for_data',
    filepath='data/raw/heart.csv',
    poke_interval=60,
    timeout=3600,
)
```

## Расписание

| Выражение | Описание |
|-----------|----------|
| `@daily` | Каждый день в полночь |
| `@hourly` | Каждый час |
| `@weekly` | Каждую неделю |
| `0 0 * * *` | Cron: каждый день в 00:00 |

## Переменные и Connections

### Через UI

Admin -> Variables / Connections

### Через код

```python
from airflow.models import Variable

# Получение
value = Variable.get("my_var")

# Установка
Variable.set("my_var", "value")
```

## Мониторинг

### Logs

```bash
# Логи конкретного task
just airflow-logs

# Или в UI: DAG -> Task -> Logs
```

### SLA

```python
task = PythonOperator(
    task_id='critical_task',
    python_callable=critical_function,
    sla=timedelta(hours=1),  # Уведомление если > 1 часа
)
```

## Команды

| Команда | Описание |
|---------|----------|
| `just airflow-up` | Запуск Airflow |
| `just airflow-down` | Остановка |
| `just airflow-logs` | Просмотр логов |

## Best Practices

1. **Idempotency** - DAG должен давать одинаковый результат при повторном запуске
2. **Atomic tasks** - каждый task должен быть независимым
3. **Avoid top-level code** - импорты и тяжёлые операции внутри функций
4. **Use sensors** - вместо sleep() используйте сенсоры
