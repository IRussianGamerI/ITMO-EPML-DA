# Отчет по домашнему заданию №5: ClearML MLOps Platform

## Описание задания

Настройка ClearML для комплексного MLOps workflow и управления экспериментами, включая трекинг экспериментов, управление моделями, пайплайны и мониторинг.

**Реализованные компоненты:**
- ClearML Server (локальный Podman Compose)
- ClearML SDK для трекинга экспериментов
- Model Registry для версионирования моделей
- ClearML Pipelines для автоматизации ML workflow
- Интеграция с существующим MLflow (параллельное логирование)

---

## 1. Настройка ClearML Server — Podman Compose

### 1.1 Архитектура системы

ClearML Server состоит из нескольких компонентов:

```
┌─────────────────────────────────────────────────────────────┐
│                    ClearML Server Stack                     │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐          │
│  │  WebServer  │  │  APIServer  │  │ FileServer  │          │
│  │   :8080     │  │   :8008     │  │   :8081     │          │
│  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘          │
│         │                │                │                 │
│         └────────────────┼────────────────┘                 │
│                          │                                  │
│  ┌─────────────┐  ┌──────┴──────┐  ┌─────────────┐          │
│  │   MongoDB   │  │Elasticsearch│  │    Redis    │          │
│  │  (metadata) │  │  (search)   │  │  (cache)    │          │
│  └─────────────┘  └─────────────┘  └─────────────┘          │
└─────────────────────────────────────────────────────────────┘
```

### 1.2 Podman Compose конфигурация

Создан файл `clearml/docker-compose.yml`:

```yaml
version: "3.6"

services:
  apiserver:
    command: [apiserver]
    container_name: clearml-apiserver
    image: clearml/server:latest
    ports:
      - "8008:8008"

  fileserver:
    command: [fileserver]
    container_name: clearml-fileserver
    image: clearml/server:latest
    ports:
      - "8081:8081"

  webserver:
    container_name: clearml-webserver
    image: clearml/webserver:latest
    ports:
      - "8080:80"

  elasticsearch:
    image: docker.elastic.co/elasticsearch/elasticsearch:8.17.0
    container_name: clearml-elastic

  mongo:
    image: mongo:7.0
    container_name: clearml-mongo

  redis:
    image: redis:7.2
    container_name: clearml-redis
```

### 1.3 Команды для управления

Добавлены команды в `Justfile`:

```bash
# Запуск ClearML Server
just clearml-up

# Остановка
just clearml-down

# Просмотр логов
just clearml-logs

# Статус контейнеров
just clearml-status
```

**Скриншот 1:** Запущенные Podman контейнеры ClearML
![Podman Containers](assets/hw5/1_clearml_podman_containers.png)

### 1.4 Настройка аутентификации

После первого запуска необходимо:

1. Открыть http://localhost:8080
2. Перейти в Settings -> Workspace -> Create new credentials
3. Скопировать `access_key` и `secret_key`
4. Создать файл `clearml.conf` на основе шаблона `clearml.conf.template`:

```python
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

**Скриншот 2:** Страница создания credentials в ClearML UI
![ClearML Credentials](assets/hw5/2_clearml_credentials.png)

---

## 2. Трекинг экспериментов

### 2.1 Интеграция ClearML SDK

Создан модуль `epml_da/clearml_utils.py` с утилитами:

```python
from clearml import Task, OutputModel

class ClearMLExperiment:
    """Context manager для управления ClearML экспериментами."""

    def __init__(self, project_name, task_name, task_type="training", tags=None):
        self.project_name = project_name
        self.task_name = task_name
        self.task_type = task_type
        self.tags = tags or []

    def __enter__(self):
        self.task = Task.init(
            project_name=self.project_name,
            task_name=self.task_name,
            task_type=self.task_type,
        )
        if self.tags:
            self.task.add_tags(self.tags)
        self._logger = self.task.get_logger()
        return self

    def log_params(self, params, section="General"):
        self.task.connect(params, name=section)

    def log_metric(self, title, value, series="train", iteration=None):
        self._logger.report_scalar(title=title, series=series, value=value, iteration=iteration or 0)

    def log_model(self, model, model_name, model_path=None, framework="scikit-learn"):
        output_model = OutputModel(task=self.task, name=model_name, framework=framework)
        # ... сохранение модели
        output_model.publish()
```

### 2.2 Автоматическое логирование

Модифицирован `scripts/train_model.py` для параллельного логирования в MLflow и ClearML:

```python
# Настройка ClearML
clearml_ctx = ClearMLExperiment(
    project_name=cfg.project_name,
    task_name=f"{model_type}_training",
    task_type="training",
    tags=[model_type, "heart_disease", "classification"],
)

# Обучение с двойным трекингом
with mlflow_ctx as mlflow_exp, clearml_ctx as clearml_exp:
    model, train_metrics, test_metrics = _train_and_evaluate(
        X_train, y_train, X_test, y_test,
        model_type, model_params, random_state,
        mlflow_exp, clearml_exp, model_output,
    )
```

**Скриншот 3:** ClearML Web UI со списком экспериментов
![ClearML Experiments](assets/hw5/3_clearml_experiments_list.png)

### 2.3 Логирование метрик и параметров

При обучении автоматически логируются:

- **Параметры модели:** n_estimators, max_depth, C, max_iter и т.д.
- **Метрики:** accuracy, f1, precision, recall (train/test)
- **Артефакты:** confusion matrix, feature importance plots
- **Метаданные:** dataset size, n_features

```python
# Логирование метрик
clearml_exp.log_metrics(test_metrics, series="test", iteration=0)
clearml_exp.log_metrics(train_metrics, series="train", iteration=0)

# Логирование графиков
clearml_exp.log_plot(
    title="Feature Importance",
    series=model_type,
    figure=fig,
)
```

**Скриншот 4:** Графики метрик в ClearML
![ClearML Metrics](assets/hw5/4_clearml_metrics_charts.png)

### 2.4 Сравнение экспериментов

ClearML позволяет сравнивать эксперименты через Web UI:

1. Выберите несколько экспериментов в списке
2. Нажмите "Compare" в контекстном меню
3. Анализируйте различия в параметрах, метриках, артефактах

**Скриншот 5:** Сравнение экспериментов в ClearML
![ClearML Compare](assets/hw5/5_clearml_compare_experiments.png)

---

## 3. Управление моделями (Model Registry)

### 3.1 Регистрация моделей

При обучении модели автоматически регистрируются в Model Registry:

```python
def log_model(self, model, model_name, model_path=None, framework="scikit-learn", labels=None, metadata=None):
    output_model = OutputModel(
        task=self.task,
        name=model_name,
        framework=framework,
        label_enumeration={str(i): label for i, label in enumerate(labels)} if labels else None,
    )

    # Сохранение весов
    joblib.dump(model, model_path)
    output_model.update_weights(weights_filename=str(model_path))

    # Метаданные
    for key, value in metadata.items():
        output_model.set_metadata(key, str(value))

    output_model.publish()
```

### 3.2 Версионирование

Каждая новая модель получает уникальный ID и версию. Метаданные включают:
- Тип модели
- Accuracy, F1-score
- Размер train/test выборок
- Дата создания

**Скриншот 6:** Model Registry в ClearML
![ClearML Model Registry](assets/hw5/6_clearml_model_registry.png)

### 3.3 Сравнение моделей

Функции для сравнения моделей:

```python
def compare_models(model_ids: list[str]) -> dict[str, dict]:
    """Сравнение моделей по метрикам."""
    results = {}
    for model_id in model_ids:
        model = Model(model_id=model_id)
        task = Task.get_task(task_id=model.task)
        results[model_id] = {
            "name": model.name,
            "metrics": task.get_last_scalar_metrics(),
            "parameters": task.get_parameters(),
        }
    return results
```

**Скриншот 7:** Сравнение моделей в Model Registry
![ClearML Model Compare](assets/hw5/7_clearml_model_compare.png)

---

## 4. ClearML Pipelines

### 4.1 Структура Pipeline

Создан файл `scripts/clearml_pipeline.py` с использованием `PipelineDecorator`:

```
┌─────────────────┐
│  download_data  │
│     (Step 1)    │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   preprocess    │
│     (Step 2)    │
└────────┬────────┘
         │
    ┌────┴────┐
    │         │
    ▼         ▼
┌───────┐ ┌───────┐
│ RF    │ │  LR   │
│(3a)   │ │ (3b)  │
└───┬───┘ └───┬───┘
    │         │
    └────┬────┘
         │
         ▼
┌─────────────────┐
│ compare_models  │
│     (Step 4)    │
└─────────────────┘
```

### 4.2 Компоненты Pipeline

```python
@PipelineDecorator.component(return_values=["data_path"], cache=True)
def download_data_step(output_path: str = "data/raw/heart.csv") -> str:
    """Загрузка данных из UCI Repository."""
    ...

@PipelineDecorator.component(return_values=["train_path", "test_path", "stats"], cache=True)
def preprocess_step(data_path: str, test_size: float = 0.2) -> tuple:
    """Предобработка: масштабирование, split."""
    ...

@PipelineDecorator.component(return_values=["model_id", "metrics", "model_type"])
def train_random_forest_step(train_path: str, test_path: str) -> tuple:
    """Обучение Random Forest."""
    ...

@PipelineDecorator.component(return_values=["model_id", "metrics", "model_type"])
def train_logistic_regression_step(train_path: str, test_path: str) -> tuple:
    """Обучение Logistic Regression."""
    ...

@PipelineDecorator.component(return_values=["best_model_id", "best_model_type", "comparison"])
def compare_models_step(rf_model_id, rf_metrics, lr_model_id, lr_metrics) -> tuple:
    """Сравнение и выбор лучшей модели."""
    ...
```

### 4.3 Запуск Pipeline

```bash
# Локальный запуск
just clearml-pipeline

# или напрямую
uv run python scripts/clearml_pipeline.py --local

# С кастомными параметрами
uv run python scripts/clearml_pipeline.py --local --test-size 0.3
```

**Скриншот 8:** Визуализация Pipeline в ClearML UI
![ClearML Pipeline](assets/hw5/8_clearml_pipeline_graph.png)

### 4.4 Мониторинг выполнения

Pipeline отображает:
- Статус каждого шага (pending, running, completed, failed)
- Время выполнения
- Логи и артефакты каждого компонента

### 4.5 Уведомления (программный способ)

В self-hosted версии уведомления настраиваются программно через ClearML SDK:

```python
from clearml import Task

# Callback при завершении задачи
def on_task_completed(task: Task):
    # Отправка в Slack через webhook
    import requests
    requests.post(
        "https://hooks.slack.com/services/YOUR/WEBHOOK/URL",
        json={"text": f"Task {task.name} completed with status {task.status}"}
    )

# Или через clearml-agent с автоматическим мониторингом
# clearml-agent daemon --queue default --create-queue
```

Альтернативы для уведомлений:
- **Slack/Telegram боты** через webhooks в коде pipeline
- **clearml-agent** с мониторингом очередей
- **ClearML Enterprise** для UI-настройки уведомлений

---

## 5. Команды для воспроизведения

### 5.1 Первоначальная настройка

```bash
# 1. Установка зависимостей
uv sync

# 2. Запуск ClearML Server (требуется Podman)
just clearml-up

# 3. Открыть http://localhost:8080 и создать credentials

# 4. Скопировать clearml.conf.template в clearml.conf и заполнить credentials
cp clearml.conf.template clearml.conf
# Отредактировать clearml.conf, добавив access_key и secret_key
```

### 5.2 Запуск экспериментов

```bash
# Обучение с Random Forest (логирование в MLflow + ClearML)
just clearml-train-rf

# Обучение с Logistic Regression
just clearml-train-lr

# Запуск полного Pipeline
just clearml-pipeline
```

### 5.3 Управление сервером

```bash
# Статус
just clearml-status

# Логи
just clearml-logs

# Остановка
just clearml-down
```

---

## 6. Структура созданных файлов

```
EPML_DA/
├── clearml/
│   └── docker-compose.yml          # Podman Compose для ClearML Server
├── clearml.conf.template           # Шаблон конфигурации SDK
├── epml_da/
│   ├── mlflow_utils.py             # Утилиты MLflow (существующие)
│   └── clearml_utils.py            # Утилиты ClearML (новые)
├── scripts/
│   ├── train_model.py              # Модифицирован: двойное логирование
│   └── clearml_pipeline.py         # ClearML Pipeline (новый)
├── assets/hw5/                     # Скриншоты для отчета
├── Justfile                        # Добавлены команды clearml-*
└── HW5_REPORT.md                   # Этот отчет
```

---

## 7. Заключение

Реализованная система ClearML обеспечивает:

1. **Полный контроль:** Локальный Podman-деплой с персистентным хранилищем
2. **Параллельный трекинг:** Одновременное логирование в MLflow и ClearML
3. **Версионирование моделей:** Автоматическая регистрация с метаданными
4. **Автоматизация:** Декларативные пайплайны с кэшированием
5. **Мониторинг:** Визуализация графов, метрик, статусов выполнения
6. **Сравнение:** Инструменты для анализа экспериментов и моделей

### Преимущества ClearML над MLflow:

| Функция | MLflow | ClearML |
|---------|--------|---------|
| Пайплайны | Нет (нужен Airflow) | Встроенные |
| Авто-логирование | Частичное | Полное |
| Model Registry | Да | Да + метаданные |
| Визуализация | Базовая | Продвинутая |
| Агенты для выполнения | Нет | Да |
| Дашборды | Нет | Да |

---

## 8. Список скриншотов

| № | Описание | Путь |
|---|----------|------|
| 1 | Podman контейнеры ClearML | `assets/hw5/1_clearml_podman_containers.png` |
| 2 | Страница credentials | `assets/hw5/2_clearml_credentials.png` |
| 3 | Список экспериментов | `assets/hw5/3_clearml_experiments_list.png` |
| 4 | Графики метрик | `assets/hw5/4_clearml_metrics_charts.png` |
| 5 | Сравнение экспериментов | `assets/hw5/5_clearml_compare_experiments.png` |
| 6 | Model Registry | `assets/hw5/6_clearml_model_registry.png` |
| 7 | Сравнение моделей | `assets/hw5/7_clearml_model_compare.png` |
| 8 | Pipeline граф | `assets/hw5/8_clearml_pipeline_graph.png` |
