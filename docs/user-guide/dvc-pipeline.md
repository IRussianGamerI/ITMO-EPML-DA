# DVC Pipeline

[DVC](https://dvc.org/) (Data Version Control) используется для версионирования данных и моделей, а также для определения воспроизводимых ML pipeline.

## Обзор Pipeline

```mermaid
graph LR
    A[download_data] --> B[preprocess]
    B --> C[train]
    C --> D[metrics.json]
    C --> E[model.pkl]
```

## Структура dvc.yaml

```yaml title="dvc.yaml"
stages:
  download_data:
    cmd: uv run python scripts/download_data.py
    deps:
      - scripts/download_data.py
    outs:
      - data/raw/heart.csv

  preprocess:
    cmd: uv run python scripts/preprocess_data.py
    deps:
      - scripts/preprocess_data.py
      - data/raw/heart.csv
    params:
      - preprocess
    outs:
      - data/processed/train.csv
      - data/processed/test.csv

  train:
    cmd: uv run python scripts/train_model.py
    deps:
      - scripts/train_model.py
      - data/processed/train.csv
      - data/processed/test.csv
    params:
      - train
    outs:
      - models/model.pkl
    metrics:
      - metrics.json:
          cache: false
```

## Команды DVC

### Запуск pipeline

```bash
# Полный запуск
just dvc-repro
# или
dvc repro

# Запуск конкретного stage
dvc repro train
```

### Просмотр метрик

```bash
# Текущие метрики
just dvc-metrics

# Сравнение с предыдущей версией
just dvc-metrics-diff
```

### Работа с данными

```bash
# Загрузка данных из remote
just dvc-pull

# Отправка данных в remote
just dvc-push

# Проверка статуса
dvc status
```

## Параметры

Параметры хранятся в `params.yaml`:

```yaml title="params.yaml"
preprocess:
  test_size: 0.2
  random_state: 42

train:
  model_type: random_forest
  n_estimators: 100
  max_depth: 10
  min_samples_split: 5
  min_samples_leaf: 2
  max_features: sqrt
```

### Изменение параметров

```bash
# Редактируем params.yaml
vim params.yaml

# Запускаем pipeline с новыми параметрами
dvc repro

# Сравниваем параметры
just dvc-params-diff
```

## DAG визуализация

```bash
dvc dag
```

Вывод:

```
+---------------+
| download_data |
+---------------+
        *
        *
        *
  +------------+
  | preprocess |
  +------------+
        *
        *
        *
    +-------+
    | train |
    +-------+
```

## Эксперименты с DVC

```bash
# Запуск эксперимента
dvc exp run -S train.n_estimators=200

# Список экспериментов
dvc exp show

# Применить лучший эксперимент
dvc exp apply <exp-name>
```

## Remote Storage

### Настройка S3

```bash
dvc remote add -d s3remote s3://mybucket/dvcstore
dvc remote modify s3remote endpointurl https://s3.amazonaws.com
```

### Локальное хранилище

```bash
dvc remote add -d localremote /path/to/storage
```

## Воспроизводимость с Docker

```bash
# Запуск pipeline в Docker
just docker-dvc-repro
```

Это гарантирует одинаковые результаты на любой машине.
