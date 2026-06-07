from __future__ import annotations

import json
from pathlib import Path
from typing import Any

DEFAULT_TASKS: list[dict[str, Any]] = [
    {
        "name": "Fix login bug",
        "priority": 10,
        "deadline": 3,
        "execution_time": 2,
        "profit": 150,
    },
    {
        "name": "Design API contracts",
        "priority": 9,
        "deadline": 4,
        "execution_time": 2,
        "profit": 120,
    },
    {
        "name": "Refactor scheduler",
        "priority": 8,
        "deadline": 6,
        "execution_time": 3,
        "profit": 110,
    },
    {
        "name": "Write unit tests",
        "priority": 7,
        "deadline": 8,
        "execution_time": 3,
        "profit": 90,
    },
    {
        "name": "Prepare deployment script",
        "priority": 5,
        "deadline": 7,
        "execution_time": 2,
        "profit": 70,
    },
    {
        "name": "Implement cache layer",
        "priority": 6,
        "deadline": 10,
        "execution_time": 4,
        "profit": 140,
    },
    {
        "name": "Code review",
        "priority": 4,
        "deadline": 9,
        "execution_time": 1,
        "profit": 40,
    },
    {
        "name": "Update documentation",
        "priority": 3,
        "deadline": 12,
        "execution_time": 2,
        "profit": 35,
    },
]


def load_tasks_from_json(path: str | Path) -> list[dict[str, Any]]:
    file_path = Path(path)
    with file_path.open("r", encoding="utf-8") as handle:
        data = json.load(handle)

    if not isinstance(data, list):
        raise ValueError("Task input file must contain a JSON list of task objects.")

    return data


def get_default_tasks() -> list[dict[str, Any]]:
    return [task.copy() for task in DEFAULT_TASKS]
