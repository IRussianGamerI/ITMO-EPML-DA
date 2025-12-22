"""Скрипт обучения модели для классификации Heart Disease с MLflow tracking."""

import argparse
import json
import sys
from pathlib import Path

import joblib
import pandas as pd
import yaml
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, f1_score, precision_score, recall_score

# Добавляем путь к модулю epml_da
sys.path.insert(0, str(Path(__file__).parent.parent))
from epml_da.mlflow_utils import (
    MLflowExperiment,
    log_confusion_matrix_plot,
    log_feature_importance_plot,
    log_roc_curve_plot,
    setup_mlflow_tracking,
)


def train_model(
    train_path: Path,
    test_path: Path,
    model_output: Path,
    metrics_output: Path,
    params_path: Path,
    use_mlflow: bool = True,
    run_name: str | None = None,
) -> None:
    """Обучение модели классификации Heart Disease с MLflow tracking.

    Args:
        train_path: Путь к тренировочным данным
        test_path: Путь к тестовым данным
        model_output: Путь для сохранения модели
        metrics_output: Путь для сохранения метрик
        params_path: Путь к файлу с параметрами
        use_mlflow: Использовать MLflow для трекинга
        run_name: Имя run в MLflow
    """
    # Загрузка параметров
    with open(params_path) as f:
        params = yaml.safe_load(f)

    model_type = params["train"]["model_type"]
    model_params = params["train"]["model_params"][model_type]
    random_state = params["train"]["random_state"]

    print(f"Обучение модели: {model_type}")
    print(f"Параметры: {model_params}")

    # Настройка MLflow (если включен)
    if use_mlflow:
        try:
            setup_mlflow_tracking()
        except Exception as e:
            print(f"⚠ Предупреждение: не удалось настроить MLflow: {e}")
            use_mlflow = False

    # Загрузка данных
    train_df = pd.read_csv(train_path)
    test_df = pd.read_csv(test_path)

    X_train = train_df.drop("target", axis=1)
    y_train = train_df["target"]
    X_test = test_df.drop("target", axis=1)
    y_test = test_df["target"]

    print(f"\nРазмер train: {X_train.shape}")
    print(f"Размер test: {X_test.shape}")

    # Context manager для MLflow (если включен)
    mlflow_ctx = (
        MLflowExperiment(
            experiment_name="Heart Disease Classification",
            run_name=run_name or f"{model_type}_run",
            tags={"model_type": model_type, "dataset": "heart_disease"},
        )
        if use_mlflow
        else None
    )

    # Выполнение обучения с или без MLflow
    if mlflow_ctx:
        with mlflow_ctx as exp:
            model, train_metrics, test_metrics = _train_and_evaluate(
                X_train, y_train, X_test, y_test, model_type, model_params, random_state, exp
            )
    else:
        model, train_metrics, test_metrics = _train_and_evaluate(
            X_train, y_train, X_test, y_test, model_type, model_params, random_state, None
        )

    print(f"\n{'=' * 50}")
    print("Метрики на тренировочной выборке:")
    for metric, value in train_metrics.items():
        print(f"  {metric}: {value:.4f}")

    print(f"\n{'=' * 50}")
    print("Метрики на тестовой выборке:")
    for metric, value in test_metrics.items():
        print(f"  {metric}: {value:.4f}")

    # Сохранение модели
    model_output.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, model_output)
    print(f"\n✓ Модель сохранена: {model_output}")

    # Сохранение метрик
    metrics = {
        "train": train_metrics,
        "test": test_metrics,
        "model_type": model_type,
        "params": model_params,
    }

    metrics_output.parent.mkdir(parents=True, exist_ok=True)
    with open(metrics_output, "w") as f:
        json.dump(metrics, f, indent=2)

    print(f"✓ Метрики сохранены: {metrics_output}")


def _train_and_evaluate(
    X_train, y_train, X_test, y_test, model_type: str, model_params: dict, random_state: int, mlflow_exp=None
):
    """Внутренняя функция для обучения и оценки модели.

    Args:
        X_train: Тренировочные признаки
        y_train: Тренировочные метки
        X_test: Тестовые признаки
        y_test: Тестовые метки
        model_type: Тип модели
        model_params: Параметры модели
        random_state: Random state
        mlflow_exp: MLflow эксперимент (опционально)

    Returns:
        Tuple[model, train_metrics, test_metrics]
    """
    # Создание модели
    if model_type == "random_forest":
        model = RandomForestClassifier(**model_params, random_state=random_state)
    elif model_type == "logistic_regression":
        model = LogisticRegression(**model_params, random_state=random_state)
    else:
        raise ValueError(f"Неизвестный тип модели: {model_type}")

    # Логирование параметров в MLflow
    if mlflow_exp:
        mlflow_exp.log_param("model_type", model_type)
        mlflow_exp.log_param("random_state", random_state)
        mlflow_exp.log_params({f"model_{k}": v for k, v in model_params.items()})

    print("\nОбучение модели...")
    model.fit(X_train, y_train)

    # Предсказания
    y_train_pred = model.predict(X_train)
    y_test_pred = model.predict(X_test)

    # Вычисление метрик
    train_metrics = {
        "accuracy": float(accuracy_score(y_train, y_train_pred)),
        "precision": float(precision_score(y_train, y_train_pred, average="binary")),
        "recall": float(recall_score(y_train, y_train_pred, average="binary")),
        "f1_score": float(f1_score(y_train, y_train_pred, average="binary")),
    }

    test_metrics = {
        "accuracy": float(accuracy_score(y_test, y_test_pred)),
        "precision": float(precision_score(y_test, y_test_pred, average="binary")),
        "recall": float(recall_score(y_test, y_test_pred, average="binary")),
        "f1_score": float(f1_score(y_test, y_test_pred, average="binary")),
    }

    # Логирование метрик в MLflow
    if mlflow_exp:
        # Train metrics
        for key, value in train_metrics.items():
            mlflow_exp.log_metric(f"train_{key}", value)

        # Test metrics
        for key, value in test_metrics.items():
            mlflow_exp.log_metric(f"test_{key}", value)

        # Логирование модели
        mlflow_exp.log_model(model, "model")

        # Логирование графиков
        try:
            log_confusion_matrix_plot(y_test, y_test_pred)
            print("✓ Confusion matrix залогирована в MLflow")
        except Exception as e:
            print(f"⚠ Ошибка при логировании confusion matrix: {e}")

        try:
            # ROC curve (нужны вероятности)
            if hasattr(model, "predict_proba"):
                y_test_proba = model.predict_proba(X_test)[:, 1]
                log_roc_curve_plot(y_test, y_test_proba)
                print("✓ ROC curve залогирована в MLflow")
        except Exception as e:
            print(f"⚠ Ошибка при логировании ROC curve: {e}")

        try:
            # Feature importance
            if hasattr(model, "feature_importances_"):
                feature_names = [f"feature_{i}" for i in range(X_train.shape[1])]
                log_feature_importance_plot(model, feature_names)
                print("✓ Feature importance залогирована в MLflow")
        except Exception as e:
            print(f"⚠ Ошибка при логировании feature importance: {e}")

    print(f"\n{'=' * 50}")
    print("Classification Report (Test):")
    print(classification_report(y_test, y_test_pred))

    return model, train_metrics, test_metrics


def main() -> None:
    """Основная функция."""
    parser = argparse.ArgumentParser(description="Обучение модели Heart Disease с MLflow tracking")
    parser.add_argument(
        "--train",
        type=Path,
        default=Path("data/processed/train.csv"),
        help="Путь к тренировочным данным",
    )
    parser.add_argument(
        "--test",
        type=Path,
        default=Path("data/processed/test.csv"),
        help="Путь к тестовым данным",
    )
    parser.add_argument(
        "--model",
        type=Path,
        default=Path("models/model.pkl"),
        help="Путь для сохранения модели",
    )
    parser.add_argument(
        "--metrics",
        type=Path,
        default=Path("metrics.json"),
        help="Путь для сохранения метрик",
    )
    parser.add_argument(
        "--params",
        type=Path,
        default=Path("params.yaml"),
        help="Путь к файлу с параметрами",
    )
    parser.add_argument(
        "--no-mlflow",
        action="store_true",
        help="Отключить MLflow tracking",
    )
    parser.add_argument(
        "--run-name",
        type=str,
        default=None,
        help="Имя run в MLflow",
    )

    args = parser.parse_args()
    train_model(
        args.train,
        args.test,
        args.model,
        args.metrics,
        args.params,
        use_mlflow=not args.no_mlflow,
        run_name=args.run_name,
    )


if __name__ == "__main__":
    main()
