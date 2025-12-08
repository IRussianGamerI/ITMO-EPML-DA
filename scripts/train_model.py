"""Скрипт обучения модели для классификации Heart Disease."""

import argparse
import json
from pathlib import Path

import joblib
import pandas as pd
import yaml  # type: ignore
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, f1_score, precision_score, recall_score


def train_model(
    train_path: Path,
    test_path: Path,
    model_output: Path,
    metrics_output: Path,
    params_path: Path,
) -> None:
    """Обучение модели классификации Heart Disease.

    Args:
        train_path: Путь к тренировочным данным
        test_path: Путь к тестовым данным
        model_output: Путь для сохранения модели
        metrics_output: Путь для сохранения метрик
        params_path: Путь к файлу с параметрами
    """
    # Загрузка параметров
    with open(params_path) as f:
        params = yaml.safe_load(f)

    model_type = params["train"]["model_type"]
    model_params = params["train"]["model_params"][model_type]
    random_state = params["train"]["random_state"]

    print(f"Обучение модели: {model_type}")
    print(f"Параметры: {model_params}")

    # Загрузка данных
    train_df = pd.read_csv(train_path)
    test_df = pd.read_csv(test_path)

    X_train = train_df.drop("target", axis=1)
    y_train = train_df["target"]
    X_test = test_df.drop("target", axis=1)
    y_test = test_df["target"]

    print(f"\nРазмер train: {X_train.shape}")
    print(f"Размер test: {X_test.shape}")

    # Создание и обучение модели
    if model_type == "random_forest":
        model = RandomForestClassifier(**model_params, random_state=random_state)
    elif model_type == "logistic_regression":
        model = LogisticRegression(**model_params, random_state=random_state)
    else:
        raise ValueError(f"Неизвестный тип модели: {model_type}")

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

    print(f"\n{'=' * 50}")
    print("Метрики на тренировочной выборке:")
    for metric, value in train_metrics.items():
        print(f"  {metric}: {value:.4f}")

    print(f"\n{'=' * 50}")
    print("Метрики на тестовой выборке:")
    for metric, value in test_metrics.items():
        print(f"  {metric}: {value:.4f}")

    print(f"\n{'=' * 50}")
    print("Classification Report (Test):")
    print(classification_report(y_test, y_test_pred))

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


def main() -> None:
    """Основная функция."""
    parser = argparse.ArgumentParser(description="Обучение модели Heart Disease")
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

    args = parser.parse_args()
    train_model(args.train, args.test, args.model, args.metrics, args.params)


if __name__ == "__main__":
    main()
