# Отчет по ДЗ 2: Версионирование данных и моделей

**Студент:** Lev Barabanshchikov
**Дата:** 8 декабря 2025
**Репозиторий:** https://github.com/IRussianGamerI/ITMO-EPML-DA

---

## Содержание

1. [Выбор инструментов](#выбор-инструментов)
2. [Настройка версионирования данных](#настройка-версионирования-данных)
3. [Настройка версионирования моделей](#настройка-версионирования-моделей)
4. [Воспроизводимость](#воспроизводимость)
5. [Инструкция по воспроизведению](#инструкция-по-воспроизведению)

---

## Выбор инструментов

### Для версионирования данных: **DVC (Data Version Control)**

**Обоснование выбора:**
- Интеграция с Git - версии данных привязаны к коммитам кода
- Поддержка различных типов remote storage (Local, S3, GCP, Azure и др.)
- Встроенная система pipeline для автоматизации ML процессов
- Lightweight подход - в Git хранятся только метаданные (.dvc файлы)
- Возможность версионирования как данных, так и моделей в едином инструменте

### Для версионирования моделей: **DVC (Model Versioning)**

**Обоснование выбора:**
- Использование единой системы для данных и моделей упрощает управление
- Автоматическое отслеживание метрик и параметров моделей
- Встроенная система сравнения версий (`dvc metrics diff`, `dvc params diff`)
- Полная воспроизводимость через DVC pipelines
- Git-like workflow для моделей

---

## Настройка версионирования данных

### 1. Установка и инициализация DVC

**Установка DVC:**

Добавлено в `pyproject.toml`:
```toml
dependencies = [
    "dvc>=3.0.0",
    "scikit-learn>=1.5.0",
    "pandas>=2.2.0",
    "joblib>=1.4.0",
]
```

**Команды для установки:**
```bash
# Синхронизация зависимостей
uv sync

# Инициализация DVC в проекте
uv run dvc init
```

**Процесс инициализации DVC:**
![dvc init screenshot](assets/hw2/1_dvc_init.png)


**Результат:** Создана директория `.dvc/` с конфигурацией и файл `.dvcignore`

### 2. Настройка Remote Storage

Использовано **локальное хранилище** для простоты воспроизведения менторами.

**Команды:**
```bash
# Создание директории для хранилища (вне Git репозитория)
mkdir -p ../.dvc_storage

# Настройка remote storage
uv run dvc remote add -d local ../.dvc_storage
```

**Конфигурация** (`.dvc/config`):
```ini
[core]
    remote = local
['remote "local"']
    url = ../.dvc_storage
```

**Скриншот конфига:**
![dvc config screenshot](assets/hw2/2_dvc_config.png)

### 3. Структура данных

Создана следующая структура:
```
data/
├── raw/              # Исходные данные
│   └── heart.csv
└── processed/        # Обработанные данные
    ├── train.csv
    ├── test.csv
    └── preprocessing_stats.json
```

### 4. Скрипт загрузки данных

Создан `scripts/download_data.py` для автоматической загрузки датасета Heart Disease из UCI ML Repository.

**Использование:**
```bash
uv run python scripts/download_data.py --output data/raw/heart.csv
```

**Характеристики датасета:**
- Размер: 303 строки, 14 колонок
- Задача: Бинарная классификация болезней сердца
- Источник: UCI ML Repository (Cleveland Heart Disease Dataset)

### 5. DVC Pipeline для данных

Создан файл `dvc.yaml` с автоматизированным pipeline:

```yaml
stages:
  download:
    cmd: uv run python scripts/download_data.py --output data/raw/heart.csv
    deps:
      - scripts/download_data.py
    outs:
      - data/raw/heart.csv

  preprocess:
    cmd: >-
      uv run python scripts/preprocess_data.py
      --input data/raw/heart.csv
      --output data/processed
      --test-size ${preprocess.test_size}
      --random-state ${preprocess.random_state}
    deps:
      - scripts/preprocess_data.py
      - data/raw/heart.csv
    params:
      - preprocess.test_size
      - preprocess.random_state
    outs:
      - data/processed/train.csv
      - data/processed/test.csv
      - data/processed/preprocessing_stats.json
```

**Скриншот `dvc repro`:**
![dvc repro screenshot](assets/hw2/3_dvc_repro.png)


### 6. Отправка данных в Remote Storage

```bash
# Отправка всех версионированных файлов
uv run dvc push
```

---

## Настройка версионирования моделей

### 1. Создание ML модели

Реализована модель для классификации Heart Disease с двумя вариантами:
- **Random Forest** (версия 1)
- **Logistic Regression** (версия 2)

**Скрипт:** `scripts/train_model.py`

### 2. Система параметров

Файл `params.yaml` содержит все гиперпараметры:

```yaml
# Предобработка данных
preprocess:
  test_size: 0.2
  random_state: 42

# Обучение модели
train:
  model_type: random_forest  # random_forest или logistic_regression
  random_state: 42

  model_params:
    random_forest:
      n_estimators: 100
      max_depth: 10
      min_samples_split: 5
      min_samples_leaf: 2
      max_features: sqrt

    logistic_regression:
      max_iter: 1000
      C: 1.0
      penalty: l2
      solver: lbfgs
```

### 3. DVC Pipeline для обучения

Добавлен stage `train` в `dvc.yaml`:

```yaml
  train:
    cmd: >-
      uv run python scripts/train_model.py
      --train data/processed/train.csv
      --test data/processed/test.csv
      --model models/model.pkl
      --metrics metrics.json
      --params params.yaml
    deps:
      - scripts/train_model.py
      - data/processed/train.csv
      - data/processed/test.csv
      - params.yaml
    params:
      - train
    outs:
      - models/model.pkl
    metrics:
      - metrics.json:
          cache: false
```

### 4. Метрики модели

DVC автоматически отслеживает метрики в `metrics.json`:

```json
{
  "train": {
    "accuracy": 0.9711,
    "precision": 0.9815,
    "recall": 0.9550,
    "f1_score": 0.9680
  },
  "test": {
    "accuracy": 0.8852,
    "precision": 0.8387,
    "recall": 0.9286,
    "f1_score": 0.8814
  },
  "model_type": "random_forest"
}
```

**Скриншот `dvc metrics show`:**
![dvc metrics screenshot](assets/hw2/4_dvc_metrics_show.png)

### 5. Версионирование моделей

**Версия 1: Random Forest**
```bash
# Обучение модели
uv run dvc repro train

# Коммит версии 1
git add dvc.yaml dvc.lock params.yaml metrics.json
git commit -m "feat: add DVC versioning with Random Forest model (v1)"

# Отправка в remote storage
uv run dvc push
```

**Метрики v1:**
- Test Accuracy: **88.52%**
- Test F1-Score: **88.14%**

**Версия 2: Logistic Regression**
```bash
# Изменение параметров
# В params.yaml: model_type: logistic_regression

# Переобучение модели
uv run dvc repro train

# Коммит версии 2
git add params.yaml dvc.lock metrics.json
git commit -m "feat: add Logistic Regression model (v2) - test accuracy 86.9%"

# Отправка в remote storage
uv run dvc push
```

**Метрики v2:**
- Test Accuracy: **86.89%**
- Test F1-Score: **86.67%**

### 6. Сравнение версий моделей

**Сравнение метрик:**
```bash
uv run dvc metrics diff
```

**Скриншот `dvc metrics diff`:**
![dvc metrics diff screenshot](assets/hw2/5_dvc_metrics_diff.png)

**Сравнение параметров:**
```bash
uv run dvc params diff
```

**Скриншот `dvc params diff`:**
![dvc parans diff screenshot](assets/hw2/6_dvc_params_diff.png)

**Выводы:**
- Random Forest показал лучшую точность на тесте (88.52% vs 86.89%)
- Logistic Regression имеет меньше переобучения
- Random Forest имеет больше параметров, но лучше generalization

---

## Воспроизводимость

### 1. Фиксация версий зависимостей

Все зависимости зафиксированы в:
- `pyproject.toml` - объявление зависимостей
- `uv.lock` - точные версии всех пакетов (включая транзитивные)

### 2. Docker контейнер

Создан `Dockerfile` с поддержкой DVC:

```dockerfile
FROM python:3.13-slim
WORKDIR /app

# Установка системных зависимостей
RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    && rm -rf /var/lib/apt/lists/*

# Установка uv и зависимостей
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv
COPY pyproject.toml uv.lock ./
COPY README.md ./
COPY epml_da ./epml_da
RUN uv sync --frozen --no-cache --no-dev

# Копирование DVC конфигурации и скриптов
COPY .dvc ./.dvc
COPY .dvcignore ./
COPY dvc.yaml dvc.lock params.yaml ./
COPY scripts ./scripts

ENV PATH="/app/.venv/bin:$PATH"
CMD ["uv", "run", "dvc", "repro"]
```

**Команды Docker:**
```bash
# Сборка образа
just docker-build

# Запуск pipeline в Docker
just docker-dvc-repro
```

**Скриншоты `just docker-build`:**
![just docker-build screenshot 1](assets/hw2/7_just_docker_build_1.png)
![just docker-build screenshot 2](assets/hw2/8_just_docker_build_2.png)

### 3. Автоматизация через Justfile

Добавлены команды для работы с DVC:

```bash
# DVC команды
just dvc-data           # Загрузка данных
just dvc-repro          # Воспроизведение pipeline
just dvc-metrics        # Просмотр метрик
just dvc-metrics-diff   # Сравнение метрик
just dvc-params-diff    # Сравнение параметров
just dvc-push           # Отправка в remote storage
just dvc-pull           # Получение из remote storage

# Docker с DVC
just docker-build       # Сборка образа
just docker-dvc-repro   # Запуск pipeline в Docker
```

**Скриншот `just --list`:**
![just list screenshot](assets/hw2/9_just_list.png)

---

## Структура проекта

```
EPML_DA/
├── .dvc/                      # DVC конфигурация
│   ├── config                 # Remote storage настройки
│   └── .gitignore
├── data/                      # Данные (версионированы DVC)
│   ├── raw/
│   │   └── heart.csv
│   └── processed/
│       ├── train.csv
│       ├── test.csv
│       └── preprocessing_stats.json
├── models/                    # Модели (версионированы DVC)
│   └── model.pkl
├── scripts/                   # Python скрипты
│   ├── download_data.py       # Загрузка данных
│   ├── preprocess_data.py     # Предобработка
│   └── train_model.py         # Обучение модели
├── assets/hw2/                # Скриншоты для отчета
├── dvc.yaml                   # DVC pipeline
├── dvc.lock                   # Зафиксированные версии
├── params.yaml                # Гиперпараметры
├── metrics.json               # Метрики модели
├── pyproject.toml             # Зависимости проекта
├── uv.lock                    # Зафиксированные версии пакетов
├── Dockerfile                 # Docker образ
├── Justfile                   # Команды для автоматизации
└── HW2_REPORT.md             # Этот отчет
```

---

## Заключение

В рамках данного домашнего задания была успешно настроена полноценная система версионирования данных и моделей с использованием DVC. Реализованы:

1. **Автоматизированный ML pipeline** с тремя стадиями (download → preprocess → train)
2. **Версионирование данных** с отслеживанием всех изменений
3. **Версионирование моделей** с метриками и параметрами
4. **Система сравнения версий** для анализа изменений
5. **Полная воспроизводимость** через Docker и фиксацию зависимостей
6. **Удобная автоматизация** через Justfile

Все требования задания выполнены.

---

## Полезные ссылки

- [DVC Documentation](https://dvc.org/doc)
- [Heart Disease Dataset](https://archive.ics.uci.edu/ml/datasets/heart+disease)
