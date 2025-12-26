# MLflow Tracking

[MLflow](https://mlflow.org/) используется для трекинга экспериментов, логирования метрик, параметров и артефактов.

## Запуск MLflow UI

```bash
just mlflow-ui
# или
uv run mlflow ui --backend-store-uri sqlite:///mlflow.db
```

Откройте http://localhost:5000 в браузере.

## Интеграция в коде

### Базовое использование

```python
from epml_da.mlflow_utils import MLflowExperiment

with MLflowExperiment(
    experiment_name="heart-disease",
    run_name="random-forest-v1"
) as exp:
    # Логирование параметров
    exp.log_param("n_estimators", 100)
    exp.log_param("max_depth", 10)

    # Обучение модели
    model.fit(X_train, y_train)

    # Логирование метрик
    exp.log_metric("accuracy", accuracy)
    exp.log_metric("f1", f1_score)

    # Логирование модели
    exp.log_model(model, "model")
```

### Context Manager

```python title="epml_da/mlflow_utils.py"
class MLflowExperiment:
    def __init__(self, experiment_name, run_name=None):
        self.experiment_name = experiment_name
        self.run_name = run_name

    def __enter__(self):
        mlflow.set_experiment(self.experiment_name)
        self.run = mlflow.start_run(run_name=self.run_name)
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        mlflow.end_run()

    def log_param(self, key, value):
        mlflow.log_param(key, value)

    def log_metric(self, key, value):
        mlflow.log_metric(key, value)

    def log_model(self, model, name):
        mlflow.sklearn.log_model(model, name)
```

## Структура данных

```
mlruns/
├── 0/                      # Default experiment
└── 123456789/              # Custom experiment
    └── abc123/             # Run ID
        ├── artifacts/
        │   └── model/
        ├── metrics/
        │   ├── accuracy
        │   └── f1
        ├── params/
        │   ├── n_estimators
        │   └── max_depth
        └── tags/
```

## Model Registry

### Регистрация модели

```python
# После обучения
mlflow.sklearn.log_model(
    model,
    "model",
    registered_model_name="heart-disease-classifier"
)
```

### Версии моделей

```python
from mlflow.tracking import MlflowClient

client = MlflowClient()

# Список версий
versions = client.search_model_versions("name='heart-disease-classifier'")

# Загрузка конкретной версии
model = mlflow.sklearn.load_model("models:/heart-disease-classifier/1")
```

## Сравнение экспериментов

В MLflow UI:

1. Перейдите в Experiments
2. Выберите несколько runs (чекбоксы)
3. Нажмите "Compare"
4. Анализируйте графики и таблицы

## Поиск лучшего эксперимента

```python
from mlflow.tracking import MlflowClient

client = MlflowClient()
experiment = client.get_experiment_by_name("heart-disease")

runs = client.search_runs(
    experiment_ids=[experiment.experiment_id],
    filter_string="metrics.accuracy > 0.85",
    order_by=["metrics.f1 DESC"],
    max_results=5
)

best_run = runs[0]
print(f"Best run: {best_run.info.run_id}")
print(f"Accuracy: {best_run.data.metrics['accuracy']}")
```

## Конфигурация

```yaml title="mlflow_config.yaml"
tracking_uri: sqlite:///mlflow.db
experiment_name: heart-disease-classification
artifact_location: ./mlartifacts
```

## Команды

| Команда | Описание |
|---------|----------|
| `just mlflow-ui` | Запуск UI на localhost:5000 |
| `just train-rf` | Обучение с логированием |
| `just train-lr` | Обучение LR с логированием |
