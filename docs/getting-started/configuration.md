# Конфигурация

## Hydra Configuration

Проект использует [Hydra](https://hydra.cc/) для управления конфигурацией.

### Структура конфигов

```
configs/
├── main.yaml           # Основной конфиг
├── model/
│   ├── rf.yaml         # Random Forest
│   └── lr.yaml         # Logistic Regression
└── preprocess/
    └── default.yaml    # Параметры предобработки
```

### Основной конфиг

```yaml title="configs/main.yaml"
defaults:
  - model: rf
  - preprocess: default

project_name: "Heart Disease Classification"
random_state: 42
```

### Конфиг модели

```yaml title="configs/model/rf.yaml"
model_type: random_forest
params:
  n_estimators: 100
  max_depth: 10
  min_samples_split: 5
  min_samples_leaf: 2
  max_features: sqrt
```

### Переопределение параметров

```bash
# Изменить модель
uv run python scripts/train_model.py model=lr

# Изменить параметры
uv run python scripts/train_model.py model.params.n_estimators=200

# Несколько изменений
uv run python scripts/train_model.py model=rf model.params.max_depth=15
```

## DVC Configuration

### Параметры в params.yaml

```yaml title="params.yaml"
preprocess:
  test_size: 0.2
  random_state: 42

train:
  model_type: random_forest
  n_estimators: 100
  max_depth: 10
```

### DVC Remote

Настройка удалённого хранилища:

```bash
# Добавить remote
dvc remote add -d myremote s3://bucket/path

# Или локальный
dvc remote add -d myremote /path/to/storage
```

## MLflow Configuration

```yaml title="mlflow_config.yaml"
tracking_uri: sqlite:///mlflow.db
experiment_name: heart-disease-classification
artifact_location: ./mlartifacts
```

## ClearML Configuration

1. Запустите ClearML Server:

```bash
just clearml-up
```

2. Создайте credentials в UI (Settings -> Workspace)

3. Скопируйте шаблон:

```bash
cp clearml.conf.template clearml.conf
```

4. Заполните credentials в `clearml.conf`:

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

## Airflow Configuration

Конфигурация в `airflow/airflow.cfg`:

```ini
[core]
dags_folder = /path/to/airflow/dags
executor = SequentialExecutor

[webserver]
web_server_port = 8085
```

Запуск:

```bash
just airflow-up
# Открыть http://localhost:8085
```

## Environment Variables

Создайте `.env` файл для локальных настроек:

```bash
# MLflow
MLFLOW_TRACKING_URI=sqlite:///mlflow.db

# ClearML
CLEARML_CONFIG_FILE=./clearml.conf

# Airflow
AIRFLOW_HOME=./airflow
```

!!! warning "Безопасность"
    Не коммитьте файлы с credentials (`.env`, `clearml.conf`) в репозиторий.
    Они добавлены в `.gitignore`.
