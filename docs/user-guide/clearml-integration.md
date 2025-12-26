# ClearML Integration

[ClearML](https://clear.ml/) - MLOps платформа для трекинга экспериментов, управления моделями и оркестрации pipeline.

## Запуск ClearML Server

```bash
# Запуск (Podman Compose)
just clearml-up

# Остановка
just clearml-down

# Логи
just clearml-logs

# Статус
just clearml-status
```

Откройте http://localhost:8080 в браузере.

## Настройка аутентификации

1. Откройте ClearML UI
2. Settings -> Workspace -> Create new credentials
3. Скопируйте `access_key` и `secret_key`
4. Создайте `clearml.conf`:

```bash
cp clearml.conf.template clearml.conf
```

5. Заполните credentials:

```ini
api {
    web_server: http://localhost:8080
    api_server: http://localhost:8008
    files_server: http://localhost:8081
    credentials {
        "access_key" = "YOUR_ACCESS_KEY"
        "secret_key" = "YOUR_SECRET_KEY"
    }
}
```

## Интеграция в коде

### Context Manager

```python
from epml_da.clearml_utils import ClearMLExperiment

with ClearMLExperiment(
    project_name="Heart Disease Classification",
    task_name="random_forest_training",
    task_type="training",
    tags=["random_forest", "classification"]
) as exp:
    # Логирование параметров
    exp.log_params({"n_estimators": 100, "max_depth": 10})

    # Обучение
    model.fit(X_train, y_train)

    # Логирование метрик
    exp.log_metrics({"accuracy": 0.88, "f1": 0.87}, series="test")

    # Регистрация модели
    exp.log_model(
        model=model,
        model_name="random_forest_heart_disease",
        model_path="models/model.pkl",
        labels=["No Disease", "Disease"]
    )
```

## Model Registry

### Регистрация модели

```python
from clearml import OutputModel

output_model = OutputModel(
    task=task,
    name="random_forest_heart_disease",
    framework="scikit-learn",
    label_enumeration={"No Disease": 0, "Disease": 1}
)

output_model.update_weights(weights_filename="models/model.pkl")
output_model.publish()
```

### Загрузка модели

```python
from clearml import Model

model = Model(model_id="abc123")
local_path = model.get_local_copy()
```

## ClearML Pipelines

### Определение pipeline

```python
from clearml import PipelineDecorator

@PipelineDecorator.component(return_values=["data_path"], cache=True)
def download_data_step():
    # Загрузка данных
    return "data/raw/heart.csv"

@PipelineDecorator.component(return_values=["train_path", "test_path"])
def preprocess_step(data_path):
    # Предобработка
    return "data/processed/train.csv", "data/processed/test.csv"

@PipelineDecorator.pipeline(name="Heart Disease Pipeline")
def ml_pipeline():
    data_path = download_data_step()
    train_path, test_path = preprocess_step(data_path)
    # ...
```

### Запуск pipeline

```bash
just clearml-pipeline
# или
uv run python scripts/clearml_pipeline.py --local
```

## Команды

| Команда | Описание |
|---------|----------|
| `just clearml-up` | Запуск сервера |
| `just clearml-down` | Остановка сервера |
| `just clearml-train-rf` | Обучение RF с трекингом |
| `just clearml-train-lr` | Обучение LR с трекингом |
| `just clearml-pipeline` | Запуск pipeline |

## Сравнение с MLflow

| Функция | MLflow | ClearML |
|---------|--------|---------|
| Трекинг экспериментов | Да | Да |
| Model Registry | Да | Да + метаданные |
| Pipelines | Нет | Да |
| Визуализация | Базовая | Продвинутая |
| Автологирование | Частичное | Полное |

## Troubleshooting

### ClearML не находит конфигурацию

```bash
# Скопируйте конфиг в домашнюю директорию
cp clearml.conf ~/clearml.conf
```

### Ошибки с Docker images на ARM64

ClearML images собраны для AMD64. На Mac M1/M2:

```bash
# Podman автоматически эмулирует
# Или используйте rosetta
softwareupdate --install-rosetta
```
