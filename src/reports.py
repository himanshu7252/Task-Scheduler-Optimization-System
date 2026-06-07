from __future__ import annotations

import csv
from pathlib import Path
from typing import Any

from .models import ScheduleResult


def ensure_parent(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)


def write_schedule_csv(path: str | Path, result: ScheduleResult) -> None:
    output_path = Path(path)
    ensure_parent(output_path)

    fieldnames = [
        "task_name",
        "priority",
        "deadline",
        "execution_time",
        "profit",
        "start_time",
        "end_time",
        "status",
        "lateness",
        "reason",
    ]

    with output_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for slot in result.scheduled_tasks:
            writer.writerow(slot.to_row())


def write_comparison_csv(path: str | Path, comparison: dict[str, Any]) -> None:
    output_path = Path(path)
    ensure_parent(output_path)

    fieldnames = list(comparison.keys())
    with output_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerow(comparison)


def write_text_report(path: str | Path, original_count: int, naive: ScheduleResult, optimized: ScheduleResult, comparison: dict[str, Any]) -> None:
    output_path = Path(path)
    ensure_parent(output_path)

    lines = [
        "Task Scheduler Optimization System Report",
        "========================================",
        f"Input tasks: {original_count}",
        f"Naive completed: {naive.completed_count}",
        f"Naive missed: {naive.missed_count}",
        f"Naive total profit: {naive.total_profit}",
        f"Optimized completed: {optimized.completed_count}",
        f"Optimized missed: {optimized.missed_count}",
        f"Optimized total profit: {optimized.total_profit}",
        f"Profit gain: {comparison['profit_gain']}",
        f"Missed task reduction: {comparison['missed_reduction']}",
        "",
        f"{optimized.algorithm_name}",
        "-" * 40,
    ]

    for slot in optimized.scheduled_tasks:
        lines.append(
            f"{slot.start_time:>3} -> {slot.end_time:<3} | {slot.task.name:<24} | deadline={slot.task.deadline:<3} | "
            f"priority={slot.task.priority:<2} | {slot.status}"
        )

    lines.extend([
        "",
        f"{naive.algorithm_name}",
        "-" * 40,
    ])

    for slot in naive.scheduled_tasks:
        lines.append(
            f"{slot.start_time:>3} -> {slot.end_time:<3} | {slot.task.name:<24} | deadline={slot.task.deadline:<3} | "
            f"priority={slot.task.priority:<2} | {slot.status}"
        )

    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
