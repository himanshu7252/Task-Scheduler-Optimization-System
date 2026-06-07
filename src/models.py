from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Mapping


@dataclass(frozen=True)
class Task:
    name: str
    priority: int
    deadline: int
    execution_time: int
    profit: int
    created_order: int = 0

    @classmethod
    def from_mapping(cls, data: Mapping[str, Any], created_order: int = 0) -> "Task":
        name = str(data.get("name", "")).strip()
        if not name:
            raise ValueError("Each task must have a non-empty name.")

        profit_value = data.get("profit", data.get("importance_score"))
        if profit_value is None:
            raise ValueError(f'Task "{name}" must include a profit or importance_score value.')

        return cls(
            name=name,
            priority=int(data["priority"]),
            deadline=int(data["deadline"]),
            execution_time=int(data["execution_time"]),
            profit=int(profit_value),
            created_order=created_order,
        )

    @property
    def density(self) -> float:
        return self.profit / self.execution_time if self.execution_time else 0.0

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class ScheduledTask:
    task: Task
    start_time: int
    end_time: int
    status: str
    reason: str = ""

    @property
    def lateness(self) -> int:
        return max(0, self.end_time - self.task.deadline)

    def to_row(self) -> dict[str, Any]:
        return {
            "task_name": self.task.name,
            "priority": self.task.priority,
            "deadline": self.task.deadline,
            "execution_time": self.task.execution_time,
            "profit": self.task.profit,
            "start_time": self.start_time,
            "end_time": self.end_time,
            "status": self.status,
            "lateness": self.lateness,
            "reason": self.reason,
        }


@dataclass
class ScheduleResult:
    algorithm_name: str
    input_tasks: list[Task]
    ordered_tasks: list[Task]
    scheduled_tasks: list[ScheduledTask]
    dropped_tasks: list[Task]
    completed_count: int
    missed_count: int
    total_profit: int
    total_execution_time: int
    max_deadline: int
