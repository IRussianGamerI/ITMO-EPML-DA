"""Скрипт обучения модели Heart Disease с использованием Hydra и Pydantic.

Поддерживает параллельное логирование в MLflow и ClearML.
"""

import json
import sys
from pathlib import Path

import hydra
import joblib
import pandas as pd
from omegaconf import DictConfig, OmegaConf
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score

# Добавляем пути для импортов
sys.path.insert(0, str(Path(__file__).parent.parent))  # для epml_da
sys.path.insert(0, str(Path(__file__).parent))  # для schemas

from schemas import MainConfig

from epml_da.clearml_utils import ClearMLExperiment
from epml_da.mlflow_utils import (
    MLflowExperiment,
    setup_mlflow_tracking,
)


def train_model(cfg: MainConfig) -> None:
    """Обучение модели с использованием валидированного конфига."""
    train_path = Path(cfg.data_processed_dir) / "train.csv"
    test_path = Path(cfg.data_processed_dir) / "test.csv"
    model_output = Path(cfg.model_path)
    metrics_output = Path(cfg.metrics_path)

    model_type = cfg.model.name
    model_params = cfg.model.params
    random_state = cfg.random_state

    print(f"Обучение модели: {model_type}")
    print(f"Параметры: {model_params}")

    # Настройка MLflow
    try:
        setup_mlflow_tracking()
        use_mlflow = True
        print("MLflow tracking включен")
    except Exception as e:
        print(f"Предупреждение: не удалось настроить MLflow: {e}")
        use_mlflow = False

    # Настройка ClearML
    try:
        # Проверяем, что ClearML сервер доступен
        from clearml import Task  # type: ignore[attr-defined]

        Task.set_offline(False)
        use_clearml = True
        print("ClearML tracking включен")
    except Exception as e:
        print(f"Предупреждение: не удалось настроить ClearML: {e}")
        use_clearml = False

    # Загрузка данных
    if not train_path.exists() or not test_path.exists():
        print(f"Ошибка: Файлы данных не найдены в {cfg.data_processed_dir}")
        return

    train_df = pd.read_csv(train_path)
    test_df = pd.read_csv(test_path)

    X_train = train_df.drop("target", axis=1)
    y_train = train_df["target"]
    X_test = test_df.drop("target", axis=1)
    y_test = test_df["target"]

    # Инициализация контекстов для трекинга
    mlflow_ctx = (
        MLflowExperiment(
            experiment_name=cfg.project_name,
            run_name=f"{model_type}_run",
            tags={"model_type": model_type, "dataset": "heart_disease"},
        )
        if use_mlflow
        else None
    )

    clearml_ctx = (
        ClearMLExperiment(
            project_name=cfg.project_name,
            task_name=f"{model_type}_training",
            task_type="training",
            tags=[model_type, "heart_disease", "classification"],
            description=f"Training {model_type} model for Heart Disease classification",
        )
        if use_clearml
        else None
    )

    # Обучение с двойным трекингом
    if mlflow_ctx and clearml_ctx:
        # Оба трекера активны
        with mlflow_ctx as mlflow_exp, clearml_ctx as clearml_exp:
            model, train_metrics, test_metrics = _train_and_evaluate(
                X_train,
                y_train,
                X_test,
                y_test,
                model_type,
                model_params,
                random_state,
                mlflow_exp,
                clearml_exp,
                model_output,
            )
    elif mlflow_ctx:
        # Только MLflow
        with mlflow_ctx as mlflow_exp:
            model, train_metrics, test_metrics = _train_and_evaluate(
                X_train,
                y_train,
                X_test,
                y_test,
                model_type,
                model_params,
                random_state,
                mlflow_exp,
                None,
                model_output,
            )
    elif clearml_ctx:
        # Только ClearML
        with clearml_ctx as clearml_exp:
            model, train_metrics, test_metrics = _train_and_evaluate(
                X_train,
                y_train,
                X_test,
                y_test,
                model_type,
                model_params,
                random_state,
                None,
                clearml_exp,
                model_output,
            )
    else:
        # Без трекинга
        model, train_metrics, test_metrics = _train_and_evaluate(
            X_train,
            y_train,
            X_test,
            y_test,
            model_type,
            model_params,
            random_state,
            None,
            None,
            model_output,
        )

    # Сохранение результатов
    model_output.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, model_output)

    metrics = {
        "train": train_metrics,
        "test": test_metrics,
        "model_type": model_type,
        "params": model_params,
    }

    with open(metrics_output, "w") as f:
        json.dump(metrics, f, indent=2)

    print("\nМодель и метрики сохранены.")


def _train_and_evaluate(
    X_train,
    y_train,
    X_test,
    y_test,
    model_type,
    model_params,
    random_state,
    mlflow_exp,
    clearml_exp,
    model_output,
):
    """Обучение и оценка модели с логированием в MLflow и ClearML."""
    # Создание модели
    if model_type == "random_forest":
        model = RandomForestClassifier(**model_params, random_state=random_state)
    elif model_type == "logistic_regression":
        model = LogisticRegression(**model_params, random_state=random_state)
    else:
        raise ValueError(f"Неизвестный тип модели: {model_type}")

    # Логирование параметров
    all_params = {**model_params, "model_type": model_type, "random_state": random_state}

    if mlflow_exp:
        mlflow_exp.log_params(model_params)
        mlflow_exp.log_param("model_type", model_type)

    if clearml_exp:
        clearml_exp.log_params(all_params, section="Model")
        clearml_exp.log_param("dataset_train_size", len(X_train))
        clearml_exp.log_param("dataset_test_size", len(X_test))
        clearml_exp.log_param("n_features", X_train.shape[1])

    # Обучение
    print("\nОбучение модели...")
    model.fit(X_train, y_train)

    # Предсказания
    y_pred = model.predict(X_test)
    y_train_pred = model.predict(X_train)

    # Расчет метрик
    train_metrics = {"accuracy": float(accuracy_score(y_train, y_train_pred))}
    test_metrics = {
        "accuracy": float(accuracy_score(y_test, y_pred)),
        "f1": float(f1_score(y_test, y_pred)),
        "precision": float(precision_score(y_test, y_pred)),
        "recall": float(recall_score(y_test, y_pred)),
    }

    print("\nМетрики на тестовой выборке:")
    for metric, value in test_metrics.items():
        print(f"   {metric}: {value:.4f}")

    # Логирование метрик в MLflow
    if mlflow_exp:
        for k, v in test_metrics.items():
            mlflow_exp.log_metric(f"test_{k}", v)
        for k, v in train_metrics.items():
            mlflow_exp.log_metric(f"train_{k}", v)
        mlflow_exp.log_model(model, "model")

    # Логирование метрик в ClearML
    if clearml_exp:
        # Логируем метрики
        clearml_exp.log_metrics(test_metrics, series="test", iteration=0)
        clearml_exp.log_metrics(train_metrics, series="train", iteration=0)

        # Регистрируем модель в Model Registry
        labels = ["No Disease", "Disease"]
        metadata = {
            "model_type": model_type,
            "accuracy": test_metrics["accuracy"],
            "f1_score": test_metrics["f1"],
            "train_samples": len(X_train),
            "test_samples": len(X_test),
        }

        clearml_exp.log_model(
            model=model,
            model_name=f"{model_type}_heart_disease",
            model_path=model_output,
            framework="scikit-learn",
            labels=labels,
            metadata=metadata,
        )

        # Логируем feature importance для Random Forest
        if hasattr(model, "feature_importances_"):
            import matplotlib.pyplot as plt
            import numpy as np

            feature_names = list(X_train.columns)
            importances = model.feature_importances_
            indices = np.argsort(importances)[::-1][:15]

            fig, ax = plt.subplots(figsize=(10, 6))
            ax.barh(range(len(indices)), importances[indices])
            ax.set_yticks(range(len(indices)))
            ax.set_yticklabels([feature_names[i] for i in indices])
            ax.set_xlabel("Feature Importance")
            ax.set_title("Top 15 Feature Importances")
            ax.invert_yaxis()
            plt.tight_layout()

            clearml_exp.log_plot(
                title="Feature Importance",
                series=model_type,
                figure=fig,
                iteration=0,
            )
            plt.close(fig)

        # Логируем confusion matrix данные
        from sklearn.metrics import confusion_matrix

        cm = confusion_matrix(y_test, y_pred)
        clearml_exp.log_artifact(
            name="confusion_matrix",
            artifact={"matrix": cm.tolist(), "labels": labels},
            metadata={"model_type": model_type},
        )

    return model, train_metrics, test_metrics


@hydra.main(version_base=None, config_path="../configs", config_name="main")
def main(cfg: DictConfig) -> None:
    try:
        raw_cfg = OmegaConf.to_container(cfg, resolve=True)
        validated_cfg = MainConfig(**raw_cfg)
        train_model(validated_cfg)
    except Exception as e:
        print(f"Ошибка валидации конфигурации: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
