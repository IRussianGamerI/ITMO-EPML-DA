"""Утилиты для работы с ClearML tracking и Model Registry."""

import logging
from pathlib import Path
from typing import Any

from clearml import Model, OutputModel, Task  # type: ignore[attr-defined]

logger = logging.getLogger(__name__)


def setup_clearml_tracking(
    project_name: str = "Heart Disease Classification",
    task_name: str = "training",
    task_type: str = "training",
    auto_connect_frameworks: bool = True,
) -> Task | None:
    """Инициализация ClearML Task для трекинга эксперимента.

    Args:
        project_name: Название проекта в ClearML.
        task_name: Название задачи/эксперимента.
        task_type: Тип задачи (training, testing, inference, etc.).
        auto_connect_frameworks: Автоматически подключать логирование фреймворков.

    Returns:
        Task объект или None при ошибке.
    """
    try:
        task = Task.init(
            project_name=project_name,
            task_name=task_name,
            task_type=task_type,
            auto_connect_frameworks={"scikit-learn": auto_connect_frameworks},
            reuse_last_task_id=False,
        )
        logger.info(f"ClearML Task initialized: {task.id}")
        return task
    except Exception as e:
        logger.warning(f"Не удалось инициализировать ClearML: {e}")
        return None


class ClearMLExperiment:
    """Context manager для управления ClearML экспериментами.

    Пример использования:
        with ClearMLExperiment(project="MyProject", task="train_v1") as exp:
            exp.log_params({"lr": 0.001, "epochs": 10})
            for epoch in range(10):
                exp.log_metric("loss", loss_value, iteration=epoch)
            exp.log_model(model, "best_model")
    """

    def __init__(
        self,
        project_name: str,
        task_name: str,
        task_type: str = "training",
        tags: list[str] | None = None,
        description: str | None = None,
        auto_connect_frameworks: bool = True,
    ):
        """Инициализация ClearML эксперимента.

        Args:
            project_name: Название проекта.
            task_name: Название задачи.
            task_type: Тип задачи (training, testing, inference, data_processing, etc.).
            tags: Теги для классификации.
            description: Описание эксперимента.
            auto_connect_frameworks: Автоматическое логирование фреймворков.
        """
        self.project_name = project_name
        self.task_name = task_name
        self.task_type = task_type
        self.tags = tags or []
        self.description = description
        self.auto_connect_frameworks = auto_connect_frameworks
        self.task: Task | None = None
        self._logger = None

    def __enter__(self) -> "ClearMLExperiment":
        """Создание и старт ClearML Task."""
        try:
            self.task = Task.init(
                project_name=self.project_name,
                task_name=self.task_name,
                task_type=self.task_type,
                auto_connect_frameworks={"scikit-learn": self.auto_connect_frameworks},
                reuse_last_task_id=False,
            )

            if self.tags:
                self.task.add_tags(self.tags)

            if self.description:
                self.task.set_comment(self.description)

            self._logger = self.task.get_logger()
            logger.info(f"ClearML Task started: {self.task.id}")

        except Exception as e:
            logger.warning(f"Не удалось запустить ClearML Task: {e}")
            self.task = None

        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        """Закрытие ClearML Task."""
        if self.task:
            if exc_type is not None:
                self.task.add_tags(["FAILED"])
                self.task.set_comment(f"Error: {exc_val}")
                logger.error(f"ClearML Task failed: {exc_val}")
            self.task.close()
            logger.info("ClearML Task closed")

    def log_param(self, key: str, value: Any) -> None:
        """Логирование одного параметра."""
        if self.task:
            self.task.set_parameter(f"General/{key}", value)

    def log_params(self, params: dict[str, Any], section: str = "General") -> None:
        """Логирование словаря параметров.

        Args:
            params: Словарь параметров.
            section: Секция для группировки параметров.
        """
        if self.task:
            self.task.connect(params, name=section)

    def log_metric(self, title: str, value: float, series: str = "train", iteration: int | None = None) -> None:
        """Логирование одной метрики.

        Args:
            title: Название метрики (например, "accuracy").
            value: Значение метрики.
            series: Серия (train/test/validation).
            iteration: Номер итерации/эпохи.
        """
        if self._logger:
            self._logger.report_scalar(title=title, series=series, value=value, iteration=iteration or 0)

    def log_metrics(self, metrics: dict[str, float], series: str = "test", iteration: int | None = None) -> None:
        """Логирование нескольких метрик.

        Args:
            metrics: Словарь {название: значение}.
            series: Серия (train/test/validation).
            iteration: Номер итерации.
        """
        if self._logger:
            for name, value in metrics.items():
                self._logger.report_scalar(title=name, series=series, value=value, iteration=iteration or 0)

    def log_model(
        self,
        model: Any,
        model_name: str,
        model_path: str | Path | None = None,
        framework: str = "scikit-learn",
        labels: list[str] | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> OutputModel | None:
        """Регистрация модели в ClearML Model Registry.

        Args:
            model: Объект модели (sklearn, pytorch, etc.).
            model_name: Название модели.
            model_path: Путь для сохранения модели.
            framework: Фреймворк (scikit-learn, pytorch, tensorflow).
            labels: Метки классов.
            metadata: Дополнительные метаданные.

        Returns:
            OutputModel объект или None.
        """
        if not self.task:
            return None

        try:
            # Создаем OutputModel
            # label_enumeration требует формат {label_name: label_id}
            label_enum = {label: i for i, label in enumerate(labels)} if labels else None

            output_model = OutputModel(
                task=self.task,
                name=model_name,
                framework=framework,
                label_enumeration=label_enum,
            )

            # Сохраняем модель
            if model_path:
                import joblib

                joblib.dump(model, model_path)
                output_model.update_weights(weights_filename=str(model_path))
            else:
                # Используем временный файл
                import tempfile

                import joblib

                with tempfile.NamedTemporaryFile(suffix=".pkl", delete=False) as f:
                    joblib.dump(model, f.name)
                    output_model.update_weights(weights_filename=f.name)

            # Добавляем метаданные
            if metadata:
                for key, value in metadata.items():
                    output_model.set_metadata(key, str(value))

            output_model.publish()
            logger.info(f"Model '{model_name}' registered in ClearML Model Registry")
            return output_model

        except Exception as e:
            logger.error(f"Ошибка при регистрации модели: {e}")
            return None

    def log_artifact(self, name: str, artifact: Any, metadata: dict[str, Any] | None = None) -> None:
        """Загрузка артефакта в ClearML.

        Args:
            name: Название артефакта.
            artifact: Объект (DataFrame, dict, файл и т.д.).
            metadata: Метаданные артефакта.
        """
        if self.task:
            self.task.upload_artifact(name=name, artifact_object=artifact, metadata=metadata)

    def log_plot(
        self,
        title: str,
        series: str,
        figure: Any = None,
        iteration: int | None = None,
    ) -> None:
        """Логирование matplotlib/plotly графика.

        Args:
            title: Название графика.
            series: Серия.
            figure: matplotlib Figure или plotly Figure.
            iteration: Итерация.
        """
        if self._logger and figure is not None:
            self._logger.report_matplotlib_figure(
                title=title,
                series=series,
                figure=figure,
                iteration=iteration or 0,
            )

    def log_confusion_matrix(
        self,
        y_true: Any,
        y_pred: Any,
        title: str = "Confusion Matrix",
        labels: list[str] | None = None,
        iteration: int | None = None,
    ) -> None:
        """Логирование матрицы ошибок.

        Args:
            y_true: Истинные метки.
            y_pred: Предсказанные метки.
            title: Заголовок.
            labels: Названия классов.
            iteration: Итерация.
        """
        if self._logger:
            self._logger.report_confusion_matrix(
                title=title,
                series="confusion_matrix",
                matrix=None,
                iteration=iteration or 0,
                yaxis="True Label",
                xaxis="Predicted Label",
                xlabels=labels,
                ylabels=labels,
            )

    @property
    def task_id(self) -> str | None:
        """ID текущей задачи."""
        return self.task.id if self.task else None


def get_model_by_name(model_name: str, project_name: str | None = None) -> Model | None:
    """Получение модели из Model Registry по имени.

    Args:
        model_name: Название модели.
        project_name: Название проекта (опционально).

    Returns:
        Model объект или None.
    """
    try:
        models = Model.query_models(
            model_name=model_name,
            project_name=project_name,
            only_published=True,
        )
        if models:
            return models[0]
        return None
    except Exception as e:
        logger.error(f"Ошибка при поиске модели: {e}")
        return None


def get_best_model(
    project_name: str,
    metric_name: str = "test_accuracy",
    minimize: bool = False,
) -> Model | None:
    """Получение лучшей модели по метрике.

    Args:
        project_name: Название проекта.
        metric_name: Название метрики для сравнения.
        minimize: True если нужно минимизировать метрику.

    Returns:
        Лучшая Model или None.
    """
    try:
        models = Model.query_models(project_name=project_name, only_published=True)
        if not models:
            return None

        # Сортируем по метрике
        def get_metric(model: Model) -> float:
            task = Task.get_task(task_id=model.task)
            if task:
                metrics = task.get_last_scalar_metrics()
                value = metrics.get(metric_name, {}).get("last", float("inf") if minimize else float("-inf"))
                return float(value)
            return float("inf") if minimize else float("-inf")

        sorted_models = sorted(models, key=get_metric, reverse=not minimize)
        return sorted_models[0] if sorted_models else None

    except Exception as e:
        logger.error(f"Ошибка при поиске лучшей модели: {e}")
        return None


def compare_models(model_ids: list[str]) -> dict[str, dict[str, Any]]:
    """Сравнение моделей по метрикам.

    Args:
        model_ids: Список ID моделей.

    Returns:
        Словарь {model_id: {metrics}}.
    """
    results = {}
    for model_id in model_ids:
        try:
            model = Model(model_id=model_id)
            task = Task.get_task(task_id=model.task)
            if task:
                results[model_id] = {
                    "name": model.name,
                    "metrics": task.get_last_scalar_metrics(),
                    "parameters": task.get_parameters(),
                }
        except Exception as e:
            logger.error(f"Ошибка при получении модели {model_id}: {e}")

    return results
