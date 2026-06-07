from __future__ import annotations

import heapq
from pathlib import Path
from typing import Any, Iterable

from .models import ScheduleResult, ScheduledTask, Task


def normalize_tasks(raw_tasks: Iterable[dict[str, Any] | Task]) -> list[Task]:
    normalized: list[Task] = []
    seen_names: set[str] = set()

    for index, raw_task in enumerate(raw_tasks, start=1):
        task = raw_task if isinstance(raw_task, Task) else Task.from_mapping(raw_task, created_order=index)

        if task.priority <= 0:
            raise ValueError(f'Task "{task.name}" must have a positive priority.')
        if task.deadline <= 0:
            raise ValueError(f'Task "{task.name}" must have a positive deadline.')
        if task.execution_time <= 0:
            raise ValueError(f'Task "{task.name}" must have a positive execution time.')
        if task.profit < 0:
            raise ValueError(f'Task "{task.name}" must have a non-negative profit.')
        if task.name in seen_names:
            raise ValueError(f'Duplicate task name detected: "{task.name}".')

        seen_names.add(task.name)
        normalized.append(task)

    if not normalized:
        raise ValueError("At least one task is required.")

    return normalized


def sort_by_deadline(tasks: list[Task]) -> list[Task]:
    return sorted(tasks, key=lambda task: (task.deadline, -task.priority, -task.profit, task.execution_time, task.created_order))


def sort_by_priority(tasks: list[Task]) -> list[Task]:
    return sorted(tasks, key=lambda task: (-task.priority, task.deadline, -task.profit, task.execution_time, task.created_order))


def build_schedule_result(algorithm_name: str, ordered_tasks: list[Task], dropped_tasks: list[Task] | None = None) -> ScheduleResult:
    scheduled_tasks: list[ScheduledTask] = []
    current_time = 0
    total_profit = 0
    completed_count = 0
    missed_count = 0

    for task in ordered_tasks:
        start_time = current_time
        end_time = start_time + task.execution_time

        if end_time <= task.deadline:
            status = "completed"
            reason = ""
            completed_count += 1
            total_profit += task.profit
        else:
            status = "missed"
            reason = f"Missed deadline by {end_time - task.deadline} time unit(s)."
            missed_count += 1

        scheduled_tasks.append(
            ScheduledTask(
                task=task,
                start_time=start_time,
                end_time=end_time,
                status=status,
                reason=reason,
            )
        )
        current_time = end_time

    max_deadline = max(task.deadline for task in ordered_tasks) if ordered_tasks else 0

    return ScheduleResult(
        algorithm_name=algorithm_name,
        input_tasks=ordered_tasks,
        ordered_tasks=ordered_tasks,
        scheduled_tasks=scheduled_tasks,
        dropped_tasks=dropped_tasks or [],
        completed_count=completed_count,
        missed_count=missed_count,
        total_profit=total_profit,
        total_execution_time=current_time,
        max_deadline=max_deadline,
    )


def naive_schedule(tasks: list[Task]) -> ScheduleResult:
    ordered = sort_by_priority(tasks)
    return build_schedule_result("Naive priority-first schedule", ordered)


def optimized_schedule(tasks: list[Task]) -> ScheduleResult:
    deadline_order = sort_by_deadline(tasks)
    heap: list[tuple[float, int, int, int, int, int, Task]] = []
    dropped_tasks: list[Task] = []
    current_time = 0

    for task in deadline_order:
        heapq.heappush(
            heap,
            (
                task.density,
                task.priority,
                task.profit,
                -task.execution_time,
                -task.deadline,
                -task.created_order,
                task,
            ),
        )
        current_time += task.execution_time

        if current_time > task.deadline:
            _, _, _, _, _, _, removed_task = heapq.heappop(heap)
            current_time -= removed_task.execution_time
            dropped_tasks.append(removed_task)

    selected_tasks = [entry[-1] for entry in heap]
    selected_order = sort_by_deadline(selected_tasks)
    return build_schedule_result("Optimized greedy heap schedule", selected_order, dropped_tasks)


def compare_results(naive: ScheduleResult, optimized: ScheduleResult) -> dict[str, Any]:
    return {
        "naive_profit": naive.total_profit,
        "optimized_profit": optimized.total_profit,
        "profit_gain": optimized.total_profit - naive.total_profit,
        "naive_completed": naive.completed_count,
        "optimized_completed": optimized.completed_count,
        "completed_gain": optimized.completed_count - naive.completed_count,
        "naive_missed": naive.missed_count,
        "optimized_missed": optimized.missed_count,
        "missed_reduction": naive.missed_count - optimized.missed_count,
    }


def load_tasks_from_file(path: str | Path) -> list[Task]:
    from .sample_data import load_tasks_from_json

    raw_tasks = load_tasks_from_json(path)
    return normalize_tasks(raw_tasks)
