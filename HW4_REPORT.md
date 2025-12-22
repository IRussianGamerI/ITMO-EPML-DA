# Отчет по домашнему заданию №4: Автоматизация ML пайплайнов

## Описание задания

Создание автоматизированных ML пайплайнов с использованием современных инструментов оркестрации и управления конфигурациями.

**Выбранные инструменты:**
- **Оркестрация:** Apache Airflow
- **Конфигурации:** Hydra + Pydantic (для валидации)

---

## 1. Настройка инструмента оркестрации (Airflow) — 4 балла

### 1.1 Установка и настройка

Apache Airflow 3.x был установлен через `uv`:

```bash
uv add "apache-airflow>=2.10.0" "hydra-core>=1.3.2" "pydantic>=2.0.0" "omegaconf>=2.3.0"
```

Инициализация Airflow в локальной директории проекта:

```bash
# Создание .env файла для автоматической загрузки переменных
echo 'AIRFLOW_HOME=/путь/к/проекту/airflow' > .env
echo 'no_proxy=*' >> .env  # Исправление для macOS

# Инициализация БД
uv run airflow db migrate
```

**Скриншот 1:** Результат установки зависимостей через uv
![uv sync](assets/hw4/1_uv_add_dependencies.png)

### 1.2 Создание workflow для ML пайплайна

Создан DAG `heart_disease_ml_pipeline` в файле `airflow/dags/heart_disease_pipeline.py`:

```python
from datetime import datetime, timedelta
from airflow import DAG
from airflow.providers.standard.operators.bash import BashOperator

PROJECT_ROOT = "/Users/bitcoin/ITMO/EPML_DA"

default_args = {
    "owner": "airflow",
    "depends_on_past": False,
    "start_date": datetime(2023, 1, 1),
    "retries": 1,
    "retry_delay": timedelta(minutes=5),
}

with DAG(
    "heart_disease_ml_pipeline",
    default_args=default_args,
    description="ML Pipeline for Heart Disease Classification using Hydra",
    schedule=None,
    catchup=False,
    tags=["ml", "hydra"],
) as dag:
    # Задачи определены ниже...
```

### 1.3 Зависимости между этапами

Пайплайн состоит из следующих этапов с четко определенными зависимостями:

```
download_data → preprocess_data → [train_random_forest, train_logistic_regression]
```

```python
download_task = BashOperator(
    task_id="download_data",
    bash_command=f"cd {PROJECT_ROOT} && uv run python scripts/download_data.py --output data/raw/heart.csv",
)

preprocess_task = BashOperator(
    task_id="preprocess_data",
    bash_command=f"cd {PROJECT_ROOT} && uv run python scripts/preprocess_data.py preprocess.test_size=0.2",
)

train_rf_task = BashOperator(
    task_id="train_random_forest",
    bash_command=f"cd {PROJECT_ROOT} && uv run python scripts/train_model.py model=rf",
)

train_lr_task = BashOperator(
    task_id="train_logistic_regression",
    bash_command=f"cd {PROJECT_ROOT} && uv run python scripts/train_model.py model=lr",
)

# Зависимости
download_task >> preprocess_task
preprocess_task >> [train_rf_task, train_lr_task]
```

**Скриншот 2:** Граф DAG в Airflow UI
![DAG Graph](assets/hw4/2_airflow_dag_graph.png)

### 1.4 Кэширование и параллельное выполнение

- **Параллельное выполнение:** Задачи `train_random_forest` и `train_logistic_regression` выполняются параллельно после завершения `preprocess_data`.
- **Кэширование:** Airflow отслеживает состояние задач; при повторном запуске можно пропустить уже выполненные этапы через UI ("Mark Success").

---

## 2. Настройка инструмента конфигураций (Hydra + Pydantic) — 3 балла

### 2.1 Структура конфигураций

Создана иерархическая структура конфигураций в папке `configs/`:

```
configs/
├── main.yaml          # Главный конфиг с defaults
├── model/             # Конфигурации моделей
│   ├── lr.yaml        # Logistic Regression
│   └── rf.yaml        # Random Forest
└── preprocess/        # Конфигурации предобработки
    └── default.yaml
```

### 2.2 Конфигурации для разных алгоритмов

**configs/main.yaml:**
```yaml
defaults:
  - preprocess: default
  - model: lr
  - _self_

project_name: "Heart Disease Classification"
random_state: 42
data_raw: "data/raw/heart.csv"
data_processed_dir: "data/processed"
model_path: "models/model.pkl"
metrics_path: "metrics.json"
```

**configs/model/rf.yaml (Random Forest):**
```yaml
name: "random_forest"
params:
  n_estimators: 100
  max_depth: 10
  min_samples_split: 5
  min_samples_leaf: 2
  max_features: "sqrt"
```

**configs/model/lr.yaml (Logistic Regression):**
```yaml
name: "logistic_regression"
params:
  max_iter: 1000
  C: 1.0
  penalty: "l2"
  solver: "lbfgs"
```

### 2.3 Валидация конфигураций (Pydantic)

Создан файл `scripts/schemas.py` со строгой валидацией:

```python
from pydantic import BaseModel, Field
from typing import Dict, Any

class PreprocessConfig(BaseModel):
    test_size: float = Field(gt=0, lt=1)  # Должен быть между 0 и 1
    random_state: int

class ModelConfig(BaseModel):
    name: str
    params: Dict[str, Any]

class MainConfig(BaseModel):
    preprocess: PreprocessConfig
    model: ModelConfig
    project_name: str
    random_state: int
    data_raw: str
    data_processed_dir: str
    model_path: str
    metrics_path: str
```

**Скриншот 3:** Пример ошибки валидации при некорректном конфиге
![Pydantic Validation](assets/hw4/3_pydantic_validation_error.png)

### 2.4 Система композиции конфигураций

Hydra позволяет легко переключаться между конфигурациями через CLI:

```bash
# Использовать Random Forest
uv run python scripts/train_model.py model=rf

# Использовать Logistic Regression с кастомными параметрами
uv run python scripts/train_model.py model=lr model.params.C=0.5
```

**Скриншот 4:** Демонстрация переключения конфигураций через CLI
![Hydra Config Override](assets/hw4/4_hydra_config_override.png)

---

## 3. Интеграция и тестирование — 2 балла

### 3.1 Интеграция инструментов

Airflow вызывает Python скрипты через `BashOperator`, передавая параметры Hydra:

```python
preprocess_task = BashOperator(
    task_id="preprocess_data",
    bash_command=f"cd {PROJECT_ROOT} && uv run python scripts/preprocess_data.py preprocess.test_size=0.2",
)
```

Скрипты используют декоратор `@hydra.main` и валидируют конфиг через Pydantic:

```python
@hydra.main(version_base=None, config_path="../configs", config_name="main")
def main(cfg: DictConfig) -> None:
    raw_cfg = OmegaConf.to_container(cfg, resolve=True)
    validated_cfg = MainConfig(**raw_cfg)  # Pydantic валидация
    train_model(validated_cfg)
```

### 3.2 Мониторинг выполнения

- **Airflow UI:** Веб-интерфейс на http://localhost:8080 для мониторинга статуса задач.
- **MLflow:** Интеграция для логирования метрик и артефактов моделей.

**Скриншот 5:** Airflow UI — успешное выполнение всех задач
![Airflow Success](assets/hw4/5_airflow_dag_success.png)

### 3.3 Уведомления о результатах

Airflow логирует результаты выполнения в консоль. Пример вывода:

```
[info] ✓ Датасет успешно загружен: data/raw/heart.csv
[info]   Размер: 303 строк, 14 колонок
[info] Обучение модели: random_forest
[info] Параметры: {'n_estimators': 100, 'max_depth': 10, ...}
[info] ✓ Модель и метрики сохранены.
```

**Скриншот 6:** Логи выполнения задачи в Airflow
![Task Logs](assets/hw4/6_airflow_task_logs.png)

### 3.4 Тестирование воспроизводимости

Пайплайн протестирован через CLI:

```bash
uv run airflow dags test heart_disease_ml_pipeline 2023-01-01
```

Результат: все 4 задачи выполнены успешно (exit code 0).

**Скриншот 7:** Результат команды `airflow dags test`
![DAG Test](assets/hw4/7_airflow_dags_test.png)

---

## 4. Интеграция с MLflow

Скрипты обучения автоматически логируют результаты в MLflow:

**Скриншот 8:** MLflow UI с результатами экспериментов
![MLflow Experiments](assets/hw4/8_mlflow_experiments.png)

---

## Команды для запуска

> **Примечание:** Переменные окружения (`AIRFLOW_HOME`, `no_proxy`) настроены в файле `.env`, который автоматически загружается при использовании `uv run`.

### Запуск Airflow
```bash
uv run airflow standalone
# Откройте http://localhost:8080 (логин: admin, пароль из консоли)
```

### Тестирование DAG без UI
```bash
uv run airflow dags test heart_disease_ml_pipeline 2023-01-01
```

### Запуск скриптов напрямую с Hydra
```bash
# Предобработка
uv run python scripts/preprocess_data.py

# Обучение с Random Forest
uv run python scripts/train_model.py model=rf

# Обучение с Logistic Regression и кастомными параметрами
uv run python scripts/train_model.py model=lr model.params.C=0.1
```

---

## Структура созданных файлов

```
EPML_DA/
├── .env                                 # Переменные окружения (AIRFLOW_HOME)
├── airflow/
│   ├── dags/
│   │   └── heart_disease_pipeline.py   # Airflow DAG
│   └── airflow.db                       # База данных Airflow (не в Git)
├── configs/
│   ├── main.yaml                        # Главный конфиг Hydra
│   ├── model/
│   │   ├── lr.yaml                      # Конфиг Logistic Regression
│   │   └── rf.yaml                      # Конфиг Random Forest
│   └── preprocess/
│       └── default.yaml                 # Конфиг предобработки
├── scripts/
│   ├── schemas.py                       # Pydantic схемы валидации
│   ├── preprocess_data.py               # Скрипт предобработки (Hydra)
│   └── train_model.py                   # Скрипт обучения (Hydra)
└── HW4_REPORT.md                        # Этот отчет
```

---

## Заключение

Реализованная система обеспечивает:

1. **Воспроизводимость:** Фиксированные конфигурации через Hydra + версионирование через Git.
2. **Гибкость:** Легкое переключение между моделями и параметрами через CLI.
3. **Надежность:** Строгая валидация параметров через Pydantic.
4. **Мониторинг:** Визуальный контроль через Airflow UI и логирование в MLflow.
5. **Масштабируемость:** Возможность добавления новых этапов и моделей без изменения архитектуры.
