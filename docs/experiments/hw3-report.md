# HW3: Трекинг экспериментов с MLflow

**Инструменты:** MLflow, scikit-learn, XGBoost

---

## Обзор

Настроена система трекинга экспериментов с MLflow для сравнения различных алгоритмов машинного обучения.

## Почему MLflow?

| Критерий | MLflow | W&B | Neptune |
|----------|--------|-----|---------|
| Локальная работа | Да | Нет | Нет |
| Web UI | Да | Да | Да |
| Model Registry | Да | Да | Да |
| Для классического ML | Да | Да | Да |

## Архитектура

```
EPML_DA/
├── mlartifacts/          # Хранилище артефактов
├── mlflow.db             # SQLite база метрик
├── mlflow_config.yaml    # Конфигурация
└── epml_da/
    └── mlflow_utils.py   # Утилиты
```

## Эксперименты

Проведено **20 экспериментов** с 8 типами алгоритмов:

- Random Forest (3 варианта)
- Logistic Regression (3 варианта)
- SVM (3 варианта: RBF, Linear, Poly)
- XGBoost (3 варианта)
- KNN (3 варианта)
- Decision Tree (2 варианта)
- Naive Bayes (1 вариант)
- AdaBoost (2 варианта)

## Лучшие результаты

| Модель | Test Accuracy | Test F1 |
|--------|---------------|---------|
| xgboost_aggressive | 0.8852 | 0.8923 |
| random_forest_deep | 0.8689 | 0.8750 |
| svm_rbf | 0.8689 | 0.8750 |
| logistic_regression | 0.8689 | 0.8667 |

## Интеграция в коде

```python
from epml_da.mlflow_utils import MLflowExperiment

with MLflowExperiment(
    experiment_name="Heart Disease Classification",
    run_name="random_forest_v1"
) as exp:
    exp.log_params(model_params)
    model.fit(X_train, y_train)
    exp.log_metrics(metrics)
    exp.log_model(model, "model")
```

## Артефакты

Для каждого эксперимента сохраняются:

- Confusion Matrix
- ROC Curve
- Feature Importance
- Обученная модель

## Команды

```bash
# Инициализация MLflow
just mlflow-setup

# Запуск UI
just mlflow-ui

# Запуск всех экспериментов
just mlflow-experiments
```

## Выводы

- XGBoost и Random Forest показали лучшие результаты
- MLflow позволяет легко сравнивать эксперименты
- Автоматическое логирование упрощает разработку

---

[Полный отчёт (HW3_REPORT.md)](https://github.com/IRussianGamerI/ITMO-EPML-DA/blob/main/HW3_REPORT.md)
