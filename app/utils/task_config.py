"""Task configuration loader."""

import yaml
from pathlib import Path
from typing import Dict
from functools import lru_cache


class TaskConfig:
    """Task configuration manager."""

    def __init__(self, config_path: str = "/app/config.yaml"):
        """Initialize task config."""
        self.config_path = Path(config_path)
        self._tasks = self._load_config()

    def _load_config(self) -> Dict:
        """Load configuration from YAML file."""
        with open(self.config_path, "r", encoding="utf-8") as f:
            config = yaml.safe_load(f)
        return config.get("tasks", {})

    def get_prompt(self, task_name: str) -> str:
        """
        Get complete prompt for a specific task with JSON format instructions.

        Args:
            task_name: Task identifier

        Returns:
            Complete prompt string with JSON format requirements

        Raises:
            ValueError: If task_name not found in config
        """
        if task_name not in self._tasks:
            raise ValueError(
                f"Task '{task_name}' not found in config. "
                f"Available tasks: {', '.join(self._tasks.keys())}"
            )

        base_prompt = self._tasks[task_name]["prompt"].strip()

        # Add JSON format instructions
        json_instruction = """

请以JSON格式回答，包含以下字段：
- match: 布尔值，true表示检测到违章/异常情况，false表示未检测到
- reason: 字符串，简洁说明判断依据"""

        return base_prompt + json_instruction

    def get_task_name(self, task_name: str) -> str:
        """Get human-readable task name."""
        if task_name not in self._tasks:
            return task_name
        return self._tasks[task_name].get("name", task_name)

    def list_tasks(self) -> list:
        """List all available tasks."""
        return list(self._tasks.keys())


@lru_cache()
def get_task_config() -> TaskConfig:
    """Get cached task configuration instance."""
    return TaskConfig()
