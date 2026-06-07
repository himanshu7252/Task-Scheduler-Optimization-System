from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

from .models import Task
from .reports import write_comparison_csv, write_schedule_csv, write_text_report
from .sample_data import get_default_tasks, load_tasks_from_json
from .scheduler import compare_results, naive_schedule, normalize_tasks, optimized_schedule


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Task Scheduler Optimization System - DSA project using sorting, greedy strategy, and heap.",
    )
    parser.add_argument(
        "--gui",
        action="store_true",
        help="Launch the Tkinter frontend instead of the terminal interface.",
    )
    parser.add_argument(
        "--input",
        default="data/sample_tasks.json",
        help="Path to a JSON file containing tasks.",
    )
    parser.add_argument(
        "--output-dir",
        default="outputs",
        help="Directory where reports and CSV files will be saved.",
    )
    parser.add_argument(
        "--sample",
        action="store_true",
        help="Use the built-in sample task list instead of reading an input file.",
    )
    return parser.parse_args()


def load_tasks(args: argparse.Namespace) -> list[Task]:
    if args.sample:
        return normalize_tasks(get_default_tasks())

    input_path = Path(args.input)
    if input_path.exists():
        return normalize_tasks(load_tasks_from_json(input_path))

    print(f"Input file not found: {input_path}. Falling back to sample tasks.")
    return normalize_tasks(get_default_tasks())


def print_schedule(result_name: str, result) -> None:
    print(f"\n{result_name}")
    print("=" * len(result_name))
    print(f"Completed: {result.completed_count}")
    print(f"Missed: {result.missed_count}")
    print(f"Total profit: {result.total_profit}")
    print("Task timeline:")
    for slot in result.scheduled_tasks:
        print(
            f"  {slot.start_time:>3} -> {slot.end_time:<3} | {slot.task.name:<24} | "
            f"deadline={slot.task.deadline:<3} | priority={slot.task.priority:<2} | {slot.status}"
        )


def print_comparison(comparison: dict[str, Any]) -> None:
    print("\nComparison")
    print("===========")
    print(f"Naive profit: {comparison['naive_profit']}")
    print(f"Optimized profit: {comparison['optimized_profit']}")
    print(f"Profit gain: {comparison['profit_gain']}")
    print(f"Naive missed: {comparison['naive_missed']}")
    print(f"Optimized missed: {comparison['optimized_missed']}")
    print(f"Missed reduction: {comparison['missed_reduction']}")


def main() -> int:
    args = parse_args()

    if args.gui:
        from .gui import launch_gui

        launch_gui()
        return 0

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    tasks = load_tasks(args)
    naive = naive_schedule(tasks)
    optimized = optimized_schedule(tasks)
    comparison = compare_results(naive, optimized)

    write_schedule_csv(output_dir / "naive_schedule.csv", naive)
    write_schedule_csv(output_dir / "optimized_schedule.csv", optimized)
    write_comparison_csv(output_dir / "comparison.csv", comparison)
    write_text_report(output_dir / "schedule_report.txt", len(tasks), naive, optimized, comparison)

    print("Task Scheduler Optimization System")
    print("==================================")
    print(f"Tasks loaded: {len(tasks)}")
    print(f"Reports saved to: {output_dir.resolve()}")
    print_schedule(naive.algorithm_name, naive)
    print_schedule(optimized.algorithm_name, optimized)
    print_comparison(comparison)
    return 0
