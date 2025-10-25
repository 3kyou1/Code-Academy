import threading
import tomllib
from pathlib import Path
from typing import Dict

from pydantic import BaseModel, Field


def get_project_root() -> Path:
    """Get the project root directory"""
    return Path(__file__).resolve().parent.parent


PROJECT_ROOT = get_project_root()
WORKSPACE_ROOT = PROJECT_ROOT / "workspace"


class LLMSettings(BaseModel):
    model: str = Field(..., description="Model name")
    base_url: str = Field(..., description="API base URL")
    api_key: str = Field(..., description="API key")
    max_tokens: int = Field(4096, description="Maximum number of tokens per request")
    temperature: float = Field(1.0, description="Sampling temperature")
    api_type: str = Field(..., description="AzureOpenai or Openai")
    api_version: str = Field(..., description="Azure Openai version if AzureOpenai")


class AppConfig(BaseModel):
    Teacherllm: Dict[str, LLMSettings]
    Studentllm: Dict[str, LLMSettings]


class Config:
    _instance = None
    _lock = threading.Lock()
    _initialized = False

    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if not self._initialized:
            with self._lock:
                if not self._initialized:
                    self._config = None
                    self._load_initial_config()
                    self._initialized = True

    @staticmethod
    def _get_config_path() -> Path:
        root = PROJECT_ROOT
        config_path = root / "config" / "config.toml"
        if config_path.exists():
            return config_path
        example_path = root / "config" / "config.example.toml"
        if example_path.exists():
            return example_path
        raise FileNotFoundError("No configuration file found in config directory")

    def _load_config(self) -> dict:
        config_path = self._get_config_path()
        with config_path.open("rb") as f:
            return tomllib.load(f)

    def _load_initial_config(self):
        raw_config = self._load_config()
        
        # 处理 Teacherllm 配置
        base_teacher = raw_config.get("Teacherllm", {})
        teacher_overrides = {
            k: v for k, v in raw_config.get("Teacherllm", {}).items() 
            if isinstance(v, dict)
        }
        teacher_default = {
            "model": base_teacher.get("model"),
            "base_url": base_teacher.get("base_url"),
            "api_key": base_teacher.get("api_key"),
            "max_tokens": base_teacher.get("max_tokens", 4096),
            "temperature": base_teacher.get("temperature", 1.0),
            "api_type": base_teacher.get("api_type", ""),
            "api_version": base_teacher.get("api_version", ""),
        }

        # 处理 Studentllm 配置
        base_student = raw_config.get("Studentllm", {})
        student_overrides = {
            k: v for k, v in raw_config.get("Studentllm", {}).items()
            if isinstance(v, dict)
        }
        student_default = {
            "model": base_student.get("model"),
            "base_url": base_student.get("base_url"),
            "api_key": base_student.get("api_key"),
            "max_tokens": base_student.get("max_tokens", 4096),
            "temperature": base_student.get("temperature", 1.0),
            "api_type": base_student.get("api_type", ""),
            "api_version": base_student.get("api_version", ""),
        }

        config_dict = {
            "Teacherllm": {
                "default": teacher_default,
                **{
                    name: {**teacher_default, **override_config}
                    for name, override_config in teacher_overrides.items()
                },
            },
            "Studentllm": {
                "default": student_default,
                **{
                    name: {**student_default, **override_config}
                    for name, override_config in student_overrides.items()
                },
            }
        }

        self._config = AppConfig(**config_dict)

    @property
    def Teacherllm(self) -> Dict[str, LLMSettings]:
        return self._config.Teacherllm

    @property
    def Studentllm(self) -> Dict[str, LLMSettings]:
        return self._config.Studentllm


config = Config()
