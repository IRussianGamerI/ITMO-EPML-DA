"""Скрипт обучения модели Heart Disease с использованием Hydra и Pydantic."""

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
    except Exception as e:
        print(f"⚠ Предупреждение: не удалось настроить MLflow: {e}")
        use_mlflow = False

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

    # MLflow tracking
    mlflow_ctx = (
        MLflowExperiment(
            experiment_name=cfg.project_name,
            run_name=f"{model_type}_run",
            tags={"model_type": model_type, "dataset": "heart_disease"},
        )
        if use_mlflow
        else None
    )

    if mlflow_ctx:
        with mlflow_ctx as exp:
            model, train_metrics, test_metrics = _train_and_evaluate(
                X_train, y_train, X_test, y_test, model_type, model_params, random_state, exp
            )
    else:
        model, train_metrics, test_metrics = _train_and_evaluate(
            X_train, y_train, X_test, y_test, model_type, model_params, random_state, None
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

    print("\n✓ Модель и метрики сохранены.")


def _train_and_evaluate(X_train, y_train, X_test, y_test, model_type, model_params, random_state, mlflow_exp):
    if model_type == "random_forest":
        model = RandomForestClassifier(**model_params, random_state=random_state)
    elif model_type == "logistic_regression":
        model = LogisticRegression(**model_params, random_state=random_state)
    else:
        raise ValueError(f"Неизвестный тип модели: {model_type}")

    if mlflow_exp:
        mlflow_exp.log_params(model_params)
        mlflow_exp.log_param("model_type", model_type)

    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)
    y_train_pred = model.predict(X_train)

    train_metrics = {"accuracy": float(accuracy_score(y_train, y_train_pred))}
    test_metrics = {
        "accuracy": float(accuracy_score(y_test, y_pred)),
        "f1": float(f1_score(y_test, y_pred)),
        "precision": float(precision_score(y_test, y_pred)),
        "recall": float(recall_score(y_test, y_pred)),
    }

    if mlflow_exp:
        for k, v in test_metrics.items():
            mlflow_exp.log_metric(f"test_{k}", v)
        mlflow_exp.log_model(model, "model")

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
