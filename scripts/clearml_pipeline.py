"""ClearML Pipeline для Heart Disease ML Workflow.

Этот скрипт создает полный ML pipeline с использованием ClearML:
1. Загрузка данных
2. Предобработка
3. Обучение моделей (Random Forest, Logistic Regression)
4. Сравнение и выбор лучшей модели

Запуск:
    uv run python scripts/clearml_pipeline.py

    # Локальный запуск (без ClearML агента):
    uv run python scripts/clearml_pipeline.py --local

    # Запуск конкретных моделей:
    uv run python scripts/clearml_pipeline.py --models rf lr
"""

import argparse
import sys
from pathlib import Path

# Добавляем пути для импортов
sys.path.insert(0, str(Path(__file__).parent.parent))
sys.path.insert(0, str(Path(__file__).parent))

import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

from clearml import PipelineDecorator, Task  # type: ignore[attr-defined]

# =============================================================================
# Pipeline Components
# =============================================================================


@PipelineDecorator.component(
    return_values=["data_path"],
    cache=True,
    task_type=Task.TaskTypes.data_processing,
)
def download_data_step(output_path: str = "data/raw/heart.csv") -> str:
    """Компонент 1: Загрузка датасета Heart Disease.

    Args:
        output_path: Путь для сохранения данных.

    Returns:
        Путь к загруженному файлу.
    """
    from pathlib import Path

    url = "https://archive.ics.uci.edu/ml/machine-learning-databases/heart-disease/processed.cleveland.data"

    column_names = [
        "age",
        "sex",
        "cp",
        "trestbps",
        "chol",
        "fbs",
        "restecg",
        "thalach",
        "exang",
        "oldpeak",
        "slope",
        "ca",
        "thal",
        "target",
    ]

    print("Загрузка данных из UCI Repository...")
    df = pd.read_csv(url, names=column_names, na_values="?")
    df["target"] = (df["target"] > 0).astype(int)

    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output, index=False)

    print(f"Данные загружены: {output}")
    print(f"  Размер: {df.shape[0]} строк, {df.shape[1]} колонок")

    return str(output)


@PipelineDecorator.component(
    return_values=["train_path", "test_path", "stats"],
    cache=True,
    task_type=Task.TaskTypes.data_processing,
)
def preprocess_step(
    data_path: str,
    output_dir: str = "data/processed",
    test_size: float = 0.2,
    random_state: int = 42,
) -> tuple[str, str, dict]:
    """Компонент 2: Предобработка данных.

    Args:
        data_path: Путь к сырым данным.
        output_dir: Директория для сохранения обработанных данных.
        test_size: Доля тестовой выборки.
        random_state: Seed для воспроизводимости.

    Returns:
        Пути к train/test файлам и статистика.
    """
    from pathlib import Path

    print(f"Предобработка данных из {data_path}...")

    df = pd.read_csv(data_path)

    # Заполнение пропусков медианой
    numeric_cols = df.select_dtypes(include=["float64", "int64"]).columns
    for col in numeric_cols:
        if df[col].isna().any() and col != "target":
            df[col] = df[col].fillna(df[col].median())

    X = df.drop("target", axis=1)
    y = df["target"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=random_state, stratify=y
    )

    # Масштабирование
    scaler = StandardScaler()
    X_train_scaled = pd.DataFrame(scaler.fit_transform(X_train), columns=X_train.columns)
    X_test_scaled = pd.DataFrame(scaler.transform(X_test), columns=X_test.columns)

    # Сохранение
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)

    train_df = pd.concat([X_train_scaled, y_train.reset_index(drop=True)], axis=1)
    test_df = pd.concat([X_test_scaled, y_test.reset_index(drop=True)], axis=1)

    train_path = output / "train.csv"
    test_path = output / "test.csv"

    train_df.to_csv(train_path, index=False)
    test_df.to_csv(test_path, index=False)

    stats = {
        "train_samples": len(train_df),
        "test_samples": len(test_df),
        "n_features": X_train.shape[1],
        "target_distribution_train": y_train.value_counts().to_dict(),
        "target_distribution_test": y_test.value_counts().to_dict(),
    }

    print("Данные обработаны:")
    print(f"  Train: {train_path} ({stats['train_samples']} samples)")
    print(f"  Test: {test_path} ({stats['test_samples']} samples)")

    return str(train_path), str(test_path), stats


@PipelineDecorator.component(
    return_values=["model_id", "metrics", "model_type"],
    cache=False,
    task_type=Task.TaskTypes.training,
)
def train_random_forest_step(
    train_path: str,
    test_path: str,
    n_estimators: int = 100,
    max_depth: int = 10,
    random_state: int = 42,
) -> tuple[str, dict, str]:
    """Компонент 3a: Обучение Random Forest.

    Args:
        train_path: Путь к train данным.
        test_path: Путь к test данным.
        n_estimators: Количество деревьев.
        max_depth: Максимальная глубина.
        random_state: Seed.

    Returns:
        ID модели, метрики, тип модели.
    """
    import tempfile

    import joblib

    from clearml import OutputModel, Task  # type: ignore[attr-defined]

    print("Обучение Random Forest...")

    train_df = pd.read_csv(train_path)
    test_df = pd.read_csv(test_path)

    X_train = train_df.drop("target", axis=1)
    y_train = train_df["target"]
    X_test = test_df.drop("target", axis=1)
    y_test = test_df["target"]

    model = RandomForestClassifier(
        n_estimators=n_estimators,
        max_depth=max_depth,
        random_state=random_state,
    )
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    metrics = {
        "accuracy": float(accuracy_score(y_test, y_pred)),
        "f1": float(f1_score(y_test, y_pred)),
        "precision": float(precision_score(y_test, y_pred)),
        "recall": float(recall_score(y_test, y_pred)),
    }

    print("Метрики Random Forest:")
    for k, v in metrics.items():
        print(f"   {k}: {v:.4f}")

    # Сохранение модели
    task = Task.current_task()
    with tempfile.NamedTemporaryFile(suffix=".pkl", delete=False) as f:
        joblib.dump(model, f.name)
        output_model = OutputModel(task=task, name="random_forest_heart_disease", framework="scikit-learn")
        output_model.update_weights(weights_filename=f.name)
        output_model.set_metadata("accuracy", str(metrics["accuracy"]))
        output_model.set_metadata("f1_score", str(metrics["f1"]))
        output_model.publish()
        model_id = output_model.id

    return model_id, metrics, "random_forest"


@PipelineDecorator.component(
    return_values=["model_id", "metrics", "model_type"],
    cache=False,
    task_type=Task.TaskTypes.training,
)
def train_logistic_regression_step(
    train_path: str,
    test_path: str,
    max_iter: int = 1000,
    C: float = 1.0,
    random_state: int = 42,
) -> tuple[str, dict, str]:
    """Компонент 3b: Обучение Logistic Regression.

    Args:
        train_path: Путь к train данным.
        test_path: Путь к test данным.
        max_iter: Максимум итераций.
        C: Параметр регуляризации.
        random_state: Seed.

    Returns:
        ID модели, метрики, тип модели.
    """
    import tempfile

    import joblib

    from clearml import OutputModel, Task  # type: ignore[attr-defined]

    print("Обучение Logistic Regression...")

    train_df = pd.read_csv(train_path)
    test_df = pd.read_csv(test_path)

    X_train = train_df.drop("target", axis=1)
    y_train = train_df["target"]
    X_test = test_df.drop("target", axis=1)
    y_test = test_df["target"]

    model = LogisticRegression(max_iter=max_iter, C=C, random_state=random_state)
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    metrics = {
        "accuracy": float(accuracy_score(y_test, y_pred)),
        "f1": float(f1_score(y_test, y_pred)),
        "precision": float(precision_score(y_test, y_pred)),
        "recall": float(recall_score(y_test, y_pred)),
    }

    print("Метрики Logistic Regression:")
    for k, v in metrics.items():
        print(f"   {k}: {v:.4f}")

    # Сохранение модели
    task = Task.current_task()
    with tempfile.NamedTemporaryFile(suffix=".pkl", delete=False) as f:
        joblib.dump(model, f.name)
        output_model = OutputModel(task=task, name="logistic_regression_heart_disease", framework="scikit-learn")
        output_model.update_weights(weights_filename=f.name)
        output_model.set_metadata("accuracy", str(metrics["accuracy"]))
        output_model.set_metadata("f1_score", str(metrics["f1"]))
        output_model.publish()
        model_id = output_model.id

    return model_id, metrics, "logistic_regression"


@PipelineDecorator.component(
    return_values=["best_model_id", "best_model_type", "comparison"],
    cache=False,
    task_type=Task.TaskTypes.qc,
)
def compare_models_step(
    rf_model_id: str,
    rf_metrics: dict,
    rf_type: str,
    lr_model_id: str,
    lr_metrics: dict,
    lr_type: str,
    metric_for_comparison: str = "f1",
) -> tuple[str, str, dict]:
    """Компонент 4: Сравнение моделей и выбор лучшей.

    Args:
        rf_model_id: ID модели Random Forest.
        rf_metrics: Метрики RF.
        rf_type: Тип модели RF.
        lr_model_id: ID модели Logistic Regression.
        lr_metrics: Метрики LR.
        lr_type: Тип модели LR.
        metric_for_comparison: Метрика для сравнения.

    Returns:
        ID лучшей модели, её тип, и сравнение.
    """
    print(f"\nСравнение моделей по метрике: {metric_for_comparison}")

    comparison = {
        "random_forest": {
            "model_id": rf_model_id,
            "metrics": rf_metrics,
        },
        "logistic_regression": {
            "model_id": lr_model_id,
            "metrics": lr_metrics,
        },
    }

    # Сравнение
    print("\n" + "=" * 50)
    print(f"{'Метрика':<15} {'Random Forest':<15} {'Log. Regression':<15}")
    print("=" * 50)

    for metric in ["accuracy", "f1", "precision", "recall"]:
        rf_val = rf_metrics.get(metric, 0)
        lr_val = lr_metrics.get(metric, 0)
        winner = "*" if rf_val > lr_val else ""
        winner_lr = "*" if lr_val > rf_val else ""
        print(f"{metric:<15} {rf_val:.4f} {winner:<7} {lr_val:.4f} {winner_lr}")

    print("=" * 50)

    # Выбор лучшей модели
    rf_score = rf_metrics.get(metric_for_comparison, 0)
    lr_score = lr_metrics.get(metric_for_comparison, 0)

    if rf_score >= lr_score:
        best_model_id = rf_model_id
        best_model_type = rf_type
        print(f"\nЛучшая модель: Random Forest ({metric_for_comparison}={rf_score:.4f})")
    else:
        best_model_id = lr_model_id
        best_model_type = lr_type
        print(f"\nЛучшая модель: Logistic Regression ({metric_for_comparison}={lr_score:.4f})")

    comparison["best_model"] = {
        "model_id": best_model_id,
        "model_type": best_model_type,
        "metric_used": metric_for_comparison,
    }

    return best_model_id, best_model_type, comparison


# =============================================================================
# Pipeline Definition
# =============================================================================


@PipelineDecorator.pipeline(
    name="Heart Disease ML Pipeline",
    project="Heart Disease Classification",
    version="1.0.0",
)
def heart_disease_pipeline(
    test_size: float = 0.2,
    random_state: int = 42,
    rf_n_estimators: int = 100,
    rf_max_depth: int = 10,
    lr_max_iter: int = 1000,
    lr_C: float = 1.0,
):
    """Полный ML Pipeline для Heart Disease Classification.

    Args:
        test_size: Доля тестовой выборки.
        random_state: Seed для воспроизводимости.
        rf_n_estimators: Количество деревьев RF.
        rf_max_depth: Глубина деревьев RF.
        lr_max_iter: Макс. итераций LR.
        lr_C: Параметр регуляризации LR.
    """
    # Шаг 1: Загрузка данных
    data_path = download_data_step(output_path="data/raw/heart.csv")

    # Шаг 2: Предобработка
    train_path, test_path, _stats = preprocess_step(
        data_path=data_path,
        output_dir="data/processed",
        test_size=test_size,
        random_state=random_state,
    )

    # Шаг 3: Обучение моделей (параллельно)
    rf_model_id, rf_metrics, rf_type = train_random_forest_step(
        train_path=train_path,
        test_path=test_path,
        n_estimators=rf_n_estimators,
        max_depth=rf_max_depth,
        random_state=random_state,
    )

    lr_model_id, lr_metrics, lr_type = train_logistic_regression_step(
        train_path=train_path,
        test_path=test_path,
        max_iter=lr_max_iter,
        C=lr_C,
        random_state=random_state,
    )

    # Шаг 4: Сравнение моделей
    best_model_id, best_model_type, comparison = compare_models_step(
        rf_model_id=rf_model_id,
        rf_metrics=rf_metrics,
        rf_type=rf_type,
        lr_model_id=lr_model_id,
        lr_metrics=lr_metrics,
        lr_type=lr_type,
        metric_for_comparison="f1",
    )

    print("\nPipeline завершен!")
    print(f"   Лучшая модель: {best_model_type} (ID: {best_model_id})")

    return best_model_id, best_model_type, comparison


# =============================================================================
# Main Entry Point
# =============================================================================


def main():
    """Точка входа для запуска pipeline."""
    parser = argparse.ArgumentParser(description="ClearML Pipeline для Heart Disease ML")
    parser.add_argument(
        "--local",
        action="store_true",
        help="Запустить локально (без ClearML агента)",
    )
    parser.add_argument(
        "--test-size",
        type=float,
        default=0.2,
        help="Доля тестовой выборки (default: 0.2)",
    )
    parser.add_argument(
        "--random-state",
        type=int,
        default=42,
        help="Random seed (default: 42)",
    )

    args = parser.parse_args()

    print("=" * 60)
    print("ClearML Pipeline: Heart Disease ML")
    print("=" * 60)

    if args.local:
        print("Режим: Локальный запуск\n")
        # Локальный запуск - выполняем компоненты последовательно
        PipelineDecorator.run_locally()

    # Запуск pipeline
    heart_disease_pipeline(
        test_size=args.test_size,
        random_state=args.random_state,
    )


if __name__ == "__main__":
    main()
