# API Reference

Справочник по основным модулям и классам проекта.

## epml_da.mlflow_utils

Утилиты для работы с MLflow.

### MLflowExperiment

Context manager для управления MLflow экспериментами.

```python
from epml_da.mlflow_utils import MLflowExperiment

with MLflowExperiment(
    experiment_name="my-experiment",
    run_name="run-1",
    tracking_uri="sqlite:///mlflow.db"
) as exp:
    exp.log_param("learning_rate", 0.01)
    exp.log_metric("accuracy", 0.95)
    exp.log_model(model, "model")
```

**Параметры:**

| Параметр | Тип | Описание |
|----------|-----|----------|
| `experiment_name` | str | Название эксперимента |
| `run_name` | str, optional | Название запуска |
| `tracking_uri` | str, optional | URI для трекинга |

**Методы:**

- `log_param(key, value)` - логирование параметра
- `log_params(params)` - логирование словаря параметров
- `log_metric(key, value)` - логирование метрики
- `log_metrics(metrics)` - логирование словаря метрик
- `log_model(model, name)` - логирование модели
- `log_artifact(path)` - логирование артефакта

---

## epml_da.clearml_utils

Утилиты для работы с ClearML.

### ClearMLExperiment

Context manager для управления ClearML экспериментами.

```python
from epml_da.clearml_utils import ClearMLExperiment

with ClearMLExperiment(
    project_name="My Project",
    task_name="training",
    task_type="training",
    tags=["experiment", "v1"]
) as exp:
    exp.log_params({"lr": 0.01})
    exp.log_metrics({"accuracy": 0.95}, series="test")
    exp.log_model(model, "my_model")
```

**Параметры:**

| Параметр | Тип | Описание |
|----------|-----|----------|
| `project_name` | str | Название проекта |
| `task_name` | str | Название задачи |
| `task_type` | str | Тип задачи (training, testing, etc.) |
| `tags` | list[str], optional | Теги |
| `description` | str, optional | Описание |

**Методы:**

- `log_param(key, value)` - логирование параметра
- `log_params(params, section)` - логирование словаря параметров
- `log_metric(title, value, series, iteration)` - логирование метрики
- `log_metrics(metrics, series, iteration)` - логирование словаря метрик
- `log_model(model, model_name, model_path, framework, labels, metadata)` - регистрация модели
- `log_artifact(name, artifact, metadata)` - загрузка артефакта
- `log_plot(title, series, figure, iteration)` - логирование графика

### Вспомогательные функции

#### get_model_by_name

```python
from epml_da.clearml_utils import get_model_by_name

model = get_model_by_name("my_model", project_name="My Project")
```

#### get_best_model

```python
from epml_da.clearml_utils import get_best_model

best = get_best_model(
    project_name="My Project",
    metric_name="test_accuracy",
    minimize=False
)
```

#### compare_models

```python
from epml_da.clearml_utils import compare_models

comparison = compare_models(["model_id_1", "model_id_2"])
```

---

## Scripts

### download_data.py

Загрузка датасета Heart Disease.

```bash
uv run python scripts/download_data.py
```

### preprocess_data.py

Предобработка данных.

```bash
uv run python scripts/preprocess_data.py
```

**Параметры (через Hydra):**

- `preprocess.test_size` - размер тестовой выборки (default: 0.2)
- `preprocess.random_state` - seed (default: 42)

### train_model.py

Обучение модели.

```bash
# Random Forest
uv run python scripts/train_model.py model=rf

# Logistic Regression
uv run python scripts/train_model.py model=lr

# С кастомными параметрами
uv run python scripts/train_model.py model=rf model.params.n_estimators=200
```

### clearml_pipeline.py

ClearML Pipeline.

```bash
# Локальный запуск
uv run python scripts/clearml_pipeline.py --local

# С параметрами
uv run python scripts/clearml_pipeline.py --local --test-size 0.3
```
