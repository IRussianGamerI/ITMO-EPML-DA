# Быстрый старт

Это руководство поможет вам быстро начать работу с проектом.

## Запуск ML Pipeline

### 1. Загрузка данных

```bash
just dvc-data
```

Эта команда загрузит датасет Heart Disease из UCI Repository.

### 2. Запуск полного pipeline

```bash
just dvc-repro
```

Pipeline включает:

1. **download_data** - загрузка данных
2. **preprocess** - предобработка и разбиение на train/test
3. **train** - обучение модели

### 3. Просмотр метрик

```bash
just dvc-metrics
```

Пример вывода:

```
Path          accuracy    f1       precision    recall
metrics.json  0.8852      0.8814   0.8387       0.9286
```

## Трекинг экспериментов

### MLflow

```bash
# Запуск MLflow UI
just mlflow-ui

# Открыть http://localhost:5000
```

### ClearML

```bash
# Запуск ClearML Server
just clearml-up

# Открыть http://localhost:8080
```

## Обучение моделей

### Random Forest

```bash
just train-rf
# или с ClearML трекингом
just clearml-train-rf
```

### Logistic Regression

```bash
just train-lr
# или с ClearML трекингом
just clearml-train-lr
```

## Доступные команды

Список всех команд:

```bash
just --list
```

| Команда | Описание |
|---------|----------|
| `just install` | Установка pre-commit hooks |
| `just check` | Проверка качества кода |
| `just test` | Запуск тестов |
| `just dvc-repro` | Запуск ML pipeline |
| `just mlflow-ui` | Запуск MLflow UI |
| `just clearml-up` | Запуск ClearML Server |
| `just train-rf` | Обучение Random Forest |

## Следующие шаги

- [DVC Pipeline](../user-guide/dvc-pipeline.md) - детали работы с DVC
- [MLflow Tracking](../user-guide/mlflow-tracking.md) - трекинг экспериментов
- [ClearML Integration](../user-guide/clearml-integration.md) - MLOps платформа
