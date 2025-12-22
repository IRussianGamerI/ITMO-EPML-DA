from typing import Any

from pydantic import BaseModel, Field


class PreprocessConfig(BaseModel):
    test_size: float = Field(gt=0, lt=1)
    random_state: int


class ModelConfig(BaseModel):
    name: str
    params: dict[str, Any]


class MainConfig(BaseModel):
    preprocess: PreprocessConfig
    model: ModelConfig
    project_name: str
    random_state: int
    data_raw: str
    data_processed_dir: str
    model_path: str
    metrics_path: str
