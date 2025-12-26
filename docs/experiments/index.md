# Отчёты об экспериментах

Документация по выполненным домашним заданиям курса "Engineering Practices in Machine Learning and Data Analysis".

## Обзор

| ДЗ | Тема | Инструменты |
|----|------|-------------|
| [HW2](hw2-report.md) | Data Version Control | DVC, Git |
| [HW3](hw3-report.md) | Experiment Tracking | MLflow |
| [HW4](hw4-report.md) | Workflow Orchestration | Apache Airflow |
| [HW5](hw5-report.md) | MLOps Platform | ClearML |

## Результаты

### Метрики моделей

| Модель | Accuracy | F1-Score | Precision | Recall |
|--------|----------|----------|-----------|--------|
| Random Forest | 0.8852 | 0.8814 | 0.8387 | 0.9286 |
| Logistic Regression | 0.8689 | 0.8667 | 0.8125 | 0.9286 |

### Сравнение подходов

```mermaid
graph LR
    subgraph HW2[HW2: DVC]
        DVC[Data Versioning]
        PIPELINE[Pipeline Definition]
    end

    subgraph HW3[HW3: MLflow]
        TRACKING[Experiment Tracking]
        REGISTRY[Model Registry]
    end

    subgraph HW4[HW4: Airflow]
        ORCHESTRATION[Workflow Orchestration]
        SCHEDULING[Task Scheduling]
    end

    subgraph HW5[HW5: ClearML]
        MLOPS[Full MLOps]
        PIPELINES[Pipelines]
    end

    HW2 --> HW3
    HW3 --> HW4
    HW4 --> HW5
```

## Воспроизведение экспериментов

### DVC Pipeline

```bash
# Полный pipeline
just dvc-repro

# Просмотр метрик
just dvc-metrics
```

### MLflow

```bash
# Запуск UI
just mlflow-ui

# Обучение с трекингом
just train-rf
```

### ClearML

```bash
# Запуск сервера
just clearml-up

# Обучение с трекингом
just clearml-train-rf

# Pipeline
just clearml-pipeline
```

### Airflow

```bash
# Запуск
just airflow-up

# Открыть http://localhost:8085
```
