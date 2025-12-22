"""Утилиты для работы с MLflow tracking."""

import logging
from pathlib import Path
from typing import Any

import mlflow
import yaml
from mlflow.tracking import MlflowClient

logger = logging.getLogger(__name__)


def setup_mlflow_tracking(config_path: Path = Path("mlflow_config.yaml")) -> None:
    """Настройка MLflow tracking из конфигурационного файла."""
    with open(config_path) as f:
        config = yaml.safe_load(f)

    tracking_uri = config["tracking"]["uri"]
    mlflow.set_tracking_uri(tracking_uri)

    # Включение автологирования
    if config["logging"].get("autolog_sklearn", False):
        # В MLflow 2.x+ параметры autolog стали более продвинутыми
        mlflow.sklearn.autolog(
            log_models=config["logging"].get("log_models", True),
            log_input_examples=False,
            log_model_signatures=True,
            log_post_training_metrics=True,
            disable=False,
            exclusive=False,
            disable_for_unsupported_versions=True,
            silent=True,
        )


def get_or_create_experiment(experiment_name: str, tags: dict | None = None) -> str:
    """Получить существующий эксперимент или создать новый."""
    client = MlflowClient()
    experiment = client.get_experiment_by_name(experiment_name)

    if experiment is not None:
        return str(experiment.experiment_id)

    # Создание нового эксперимента
    return str(mlflow.create_experiment(name=experiment_name, tags=tags or {}))


class MLflowExperiment:
    """Modern context manager для управления MLflow runs."""

    def __init__(
        self,
        experiment_name: str,
        run_name: str | None = None,
        tags: dict | None = None,
        description: str | None = None,
    ):
        self.experiment_name = experiment_name
        self.run_name = run_name
        self.tags = tags or {}
        if description:
            self.tags["mlflow.note.content"] = description
        self.run = None

    def __enter__(self) -> "MLflowExperiment":
        mlflow.set_experiment(self.experiment_name)
        # В MLflow 2.x+ лучше использовать start_run как context manager внутри или явно
        self.run = mlflow.start_run(run_name=self.run_name, tags=self.tags)
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        if exc_type is not None:
            mlflow.set_tag("mlflow.runName", f"FAILED: {self.run_name or 'unnamed'}")
            mlflow.set_tag("error", str(exc_val))
        mlflow.end_run()

    def log_param(self, key: str, value: Any) -> None:
        mlflow.log_param(key, value)

    def log_params(self, params: dict) -> None:
        mlflow.log_params(params)

    def log_metric(self, key: str, value: float, step: int | None = None) -> None:
        mlflow.log_metric(key, value, step=step)

    def log_metrics(self, metrics: dict, step: int | None = None) -> None:
        mlflow.log_metrics(metrics, step=step)

    def log_model(self, model: Any, name: str, **kwargs: Any) -> None:
        """Логирование модели с использованием современных сигнатур."""
        # Используем name вместо artifact_path для избежания DeprecationWarning в новых версиях
        mlflow.sklearn.log_model(sk_model=model, artifact_path=name, **kwargs)

    def log_artifact(self, local_path: str, artifact_path: str | None = None) -> None:
        mlflow.log_artifact(local_path, artifact_path)

    def log_figure(self, figure: Any, artifact_file: str) -> None:
        mlflow.log_figure(figure, artifact_file)


def log_confusion_matrix_plot(y_true: Any, y_pred: Any, artifact_file: str = "confusion_matrix.png") -> None:
    import matplotlib.pyplot as plt
    from sklearn.metrics import ConfusionMatrixDisplay, confusion_matrix

    cm = confusion_matrix(y_true, y_pred)
    disp = ConfusionMatrixDisplay(confusion_matrix=cm)
    fig, ax = plt.subplots(figsize=(8, 6))
    disp.plot(ax=ax, cmap="Blues")
    plt.title("Confusion Matrix")
    plt.tight_layout()
    mlflow.log_figure(fig, artifact_file)
    plt.close(fig)


def log_roc_curve_plot(y_true: Any, y_proba: Any, artifact_file: str = "roc_curve.png") -> None:
    import matplotlib.pyplot as plt
    from sklearn.metrics import RocCurveDisplay, auc, roc_curve

    fpr, tpr, _ = roc_curve(y_true, y_proba)
    roc_auc = auc(fpr, tpr)
    fig, ax = plt.subplots(figsize=(8, 6))
    display = RocCurveDisplay(fpr=fpr, tpr=tpr, roc_auc=roc_auc)
    display.plot(ax=ax)
    plt.title("ROC Curve")
    plt.tight_layout()
    mlflow.log_figure(fig, artifact_file)
    plt.close(fig)


def log_feature_importance_plot(
    model: Any,
    feature_names: list,
    artifact_file: str = "feature_importance.png",
    top_n: int = 15,
) -> None:
    import matplotlib.pyplot as plt
    import numpy as np

    if not hasattr(model, "feature_importances_"):
        return

    importances = model.feature_importances_
    indices = np.argsort(importances)[::-1][:top_n]

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.barh(range(len(indices)), importances[indices])
    ax.set_yticks(range(len(indices)))
    ax.set_yticklabels([feature_names[i] for i in indices])
    ax.set_xlabel("Feature Importance")
    ax.set_title(f"Top {top_n} Feature Importances")
    ax.invert_yaxis()
    plt.tight_layout()
    mlflow.log_figure(fig, artifact_file)
    plt.close(fig)
