# EPML_DA

Engineering Practices in Machine Learning and Data Analysis

## Обзор проекта

Этот проект демонстрирует лучшие практики разработки ML-систем, включая:

- **Версионирование данных** с DVC
- **Трекинг экспериментов** с MLflow и ClearML
- **Оркестрация** с Apache Airflow
- **CI/CD** с GitHub Actions
- **Контейнеризация** с Docker

## Быстрый старт

```bash
# Клонирование репозитория
git clone https://github.com/IRussianGamerI/ITMO-EPML-DA.git
cd EPML_DA

# Установка зависимостей
uv sync

# Запуск ML pipeline
just dvc-repro
```

## Архитектура

```mermaid
graph TB
    subgraph Data[Data Layer]
        RAW[Raw Data]
        PROCESSED[Processed Data]
    end

    subgraph ML[ML Pipeline]
        PREPROCESS[Preprocessing]
        TRAIN[Model Training]
        EVAL[Evaluation]
    end

    subgraph Tracking[Experiment Tracking]
        MLFLOW[MLflow]
        CLEARML[ClearML]
    end

    subgraph Orchestration[Orchestration]
        DVC[DVC Pipeline]
        AIRFLOW[Apache Airflow]
    end

    RAW --> PREPROCESS
    PREPROCESS --> PROCESSED
    PROCESSED --> TRAIN
    TRAIN --> EVAL

    TRAIN --> MLFLOW
    TRAIN --> CLEARML

    DVC --> ML
    AIRFLOW --> ML
```

## Структура проекта

```
EPML_DA/
├── data/               # Данные (версионируются DVC)
│   ├── raw/            # Исходные данные
│   └── processed/      # Обработанные данные
├── models/             # Обученные модели
├── scripts/            # Python скрипты pipeline
├── epml_da/            # Основной пакет
├── configs/            # Конфигурации Hydra
├── airflow/            # DAG-и Apache Airflow
├── clearml/            # Конфигурация ClearML Server
├── notebooks/          # Jupyter notebooks
└── docs/               # Документация
```

## Содержание документации

- [Установка](getting-started/installation.md) - как установить проект
- [Быстрый старт](getting-started/quickstart.md) - первые шаги
- [DVC Pipeline](user-guide/dvc-pipeline.md) - работа с данными
- [MLflow](user-guide/mlflow-tracking.md) - трекинг экспериментов
- [ClearML](user-guide/clearml-integration.md) - MLOps платформа
- [Airflow](user-guide/airflow-orchestration.md) - оркестрация
