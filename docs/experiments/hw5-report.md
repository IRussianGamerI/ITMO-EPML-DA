# HW5: ClearML MLOps Platform

**Инструменты:** ClearML, Podman Compose, MLflow

---

## Обзор

Настроена полноценная MLOps платформа ClearML для управления экспериментами, моделями и pipeline.

## Архитектура

```
ClearML Server Stack
├── WebServer (:8080)      # UI
├── APIServer (:8008)      # REST API
├── FileServer (:8081)     # Артефакты
├── MongoDB               # Метаданные
├── Elasticsearch         # Поиск
└── Redis                 # Кэш
```

## Компоненты

### 1. ClearML Server (Docker)

```yaml
services:
  apiserver:
    image: clearml/server:latest
    ports: ["8008:8008"]

  fileserver:
    image: clearml/server:latest
    ports: ["8081:8081"]

  webserver:
    image: clearml/webserver:latest
    ports: ["8080:80"]

  mongo:
    image: mongo:7.0

  elasticsearch:
    image: elasticsearch:8.17.0

  redis:
    image: redis:7.2
```

### 2. ClearML SDK

```python
from epml_da.clearml_utils import ClearMLExperiment

with ClearMLExperiment(
    project_name="Heart Disease Classification",
    task_name="random_forest_training",
    tags=["random_forest", "classification"]
) as exp:
    exp.log_params(model_params)
    exp.log_metrics(metrics, series="test")
    exp.log_model(model, "random_forest_heart_disease")
```

### 3. ClearML Pipeline

```python
from clearml import PipelineDecorator

@PipelineDecorator.component(return_values=["data_path"])
def download_data_step():
    ...

@PipelineDecorator.pipeline(name="Heart Disease Pipeline")
def ml_pipeline():
    data_path = download_data_step()
    train_path, test_path = preprocess_step(data_path)
    rf_model = train_rf_step(train_path, test_path)
    lr_model = train_lr_step(train_path, test_path)
    best_model = compare_models_step(rf_model, lr_model)
```

## Model Registry

Модели автоматически регистрируются с метаданными:

- Тип модели
- Метрики (accuracy, f1, precision, recall)
- Размер выборок
- Labels

## Результаты

| Модель | Accuracy | F1-Score |
|--------|----------|----------|
| Random Forest | 0.8852 | 0.8814 |
| Logistic Regression | 0.8689 | 0.8667 |

## Команды

```bash
# Запуск ClearML Server
just clearml-up

# Остановка
just clearml-down

# Обучение с трекингом
just clearml-train-rf
just clearml-train-lr

# Pipeline
just clearml-pipeline
```

## Сравнение с MLflow

| Функция | MLflow | ClearML |
|---------|--------|---------|
| Трекинг | Да | Да |
| Model Registry | Да | Да + метаданные |
| Pipelines | Нет | Да |
| Агенты | Нет | Да |

## Выводы

- ClearML предоставляет полный MLOps стек
- Встроенные pipeline упрощают автоматизацию
- Параллельное логирование с MLflow работает корректно

---

[Полный отчёт (HW5_REPORT.md)](https://github.com/IRussianGamerI/ITMO-EPML-DA/blob/main/HW5_REPORT.md)
