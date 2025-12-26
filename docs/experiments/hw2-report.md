# HW2: Версионирование данных и моделей

**Инструменты:** DVC, Git

---

## Обзор

В рамках этого задания настроена система версионирования данных и моделей с использованием DVC.

## Выбор инструментов

### DVC (Data Version Control)

- Интеграция с Git - версии данных привязаны к коммитам кода
- Поддержка различных remote storage (Local, S3, GCP, Azure)
- Встроенная система pipeline для автоматизации ML процессов
- Lightweight подход - в Git хранятся только метаданные (.dvc файлы)

## Структура Pipeline

```mermaid
graph LR
    A[download_data] --> B[preprocess]
    B --> C[train]
    C --> D[metrics.json]
    C --> E[model.pkl]
```

## DVC Pipeline (dvc.yaml)

```yaml
stages:
  download:
    cmd: uv run python scripts/download_data.py --output data/raw/heart.csv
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

## Результаты

### Версия 1: Random Forest

| Метрика | Train | Test |
|---------|-------|------|
| Accuracy | 0.9711 | 0.8852 |
| F1-Score | 0.9680 | 0.8814 |
| Precision | 0.9815 | 0.8387 |
| Recall | 0.9550 | 0.9286 |

### Версия 2: Logistic Regression

| Метрика | Train | Test |
|---------|-------|------|
| Accuracy | 0.8636 | 0.8689 |
| F1-Score | 0.8581 | 0.8667 |
| Precision | 0.8372 | 0.8125 |
| Recall | 0.8800 | 0.9286 |

## Команды

```bash
# Запуск pipeline
just dvc-repro

# Просмотр метрик
just dvc-metrics

# Сравнение версий
just dvc-metrics-diff
just dvc-params-diff

# Push/Pull данных
just dvc-push
just dvc-pull
```

## Выводы

- Random Forest показал лучшую точность (88.52% vs 86.89%)
- Logistic Regression имеет меньше переобучения
- DVC обеспечивает полную воспроизводимость экспериментов

---

[Полный отчёт (HW2_REPORT.md)](https://github.com/IRussianGamerI/ITMO-EPML-DA/blob/main/HW2_REPORT.md)
