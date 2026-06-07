from __future__ import annotations

import json
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from pathlib import Path
from typing import Any

from .models import Task
from .reports import write_comparison_csv, write_schedule_csv, write_text_report
from .sample_data import get_default_tasks, load_tasks_from_json
from .scheduler import compare_results, naive_schedule, normalize_tasks, optimized_schedule


class SchedulerGUI:
    def __init__(self) -> None:
        self.root = tk.Tk()
        self.root.title("Task Scheduler Optimization System")
        self.root.geometry("1180x760")
        self.root.minsize(1050, 680)

        self.output_dir = Path("outputs")
        self.status_var = tk.StringVar(value="Load tasks or use sample data, then click Run Schedule.")
        self.source_var = tk.StringVar(value="sample")
        self.input_file_var = tk.StringVar(value="data/sample_tasks.json")

        self.fields = ["name", "priority", "deadline", "execution_time", "profit"]
        self.task_rows: list[dict[str, tk.Entry]] = []
        self.result_text: tk.Text | None = None
        self.tree: ttk.Treeview | None = None
        self._build_layout()
        self.load_sample_tasks()

    def _build_layout(self) -> None:
        self.root.configure(bg="#101418")
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TFrame", background="#101418")
        style.configure("TLabel", background="#101418", foreground="#e8eef5", font=("Segoe UI", 10))
        style.configure("Header.TLabel", font=("Segoe UI", 18, "bold"), foreground="#f8fafc")
        style.configure("Sub.TLabel", font=("Segoe UI", 10), foreground="#b8c2cc")
        style.configure("TButton", font=("Segoe UI", 10, "bold"), padding=8)
        style.configure("Treeview", font=("Segoe UI", 9), rowheight=24)
        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"))

        container = ttk.Frame(self.root, padding=16)
        container.pack(fill="both", expand=True)

        header = ttk.Frame(container)
        header.pack(fill="x")
        ttk.Label(header, text="Task Scheduler Optimization System", style="Header.TLabel").pack(anchor="w")
        ttk.Label(
            header,
            text="A visual DSA demo using sorting, heap-based greedy scheduling, and report generation.",
            style="Sub.TLabel",
        ).pack(anchor="w", pady=(4, 12))

        top_panel = ttk.Frame(container)
        top_panel.pack(fill="x", pady=(0, 12))

        left = ttk.Frame(top_panel)
        left.pack(side="left", fill="x", expand=True)

        source_row = ttk.Frame(left)
        source_row.pack(fill="x", pady=(0, 8))
        ttk.Radiobutton(source_row, text="Use sample data", value="sample", variable=self.source_var, command=self._toggle_source).pack(side="left", padx=(0, 14))
        ttk.Radiobutton(source_row, text="Load JSON file", value="file", variable=self.source_var, command=self._toggle_source).pack(side="left")

        file_row = ttk.Frame(left)
        file_row.pack(fill="x", pady=(0, 8))
        self.file_entry = ttk.Entry(file_row, textvariable=self.input_file_var, width=60)
        self.file_entry.pack(side="left", fill="x", expand=True)
        ttk.Button(file_row, text="Browse", command=self.browse_file).pack(side="left", padx=(8, 0))

        button_row = ttk.Frame(left)
        button_row.pack(fill="x", pady=(0, 8))
        ttk.Button(button_row, text="Load Sample", command=self.load_sample_tasks).pack(side="left", padx=(0, 8))
        ttk.Button(button_row, text="Load JSON", command=self.load_json_tasks).pack(side="left", padx=(0, 8))
        ttk.Button(button_row, text="Run Schedule", command=self.run_schedule).pack(side="left", padx=(0, 8))
        ttk.Button(button_row, text="Save Reports", command=self.save_reports).pack(side="left")

        right = ttk.Frame(top_panel)
        right.pack(side="right", fill="y")
        status_box = ttk.LabelFrame(right, text="Status", padding=10)
        status_box.pack(fill="both", expand=True)
        ttk.Label(status_box, textvariable=self.status_var, wraplength=300, justify="left").pack(anchor="w")

        body = ttk.Frame(container)
        body.pack(fill="both", expand=True)

        input_frame = ttk.LabelFrame(body, text="Task Input", padding=10)
        input_frame.pack(side="left", fill="both", expand=True, padx=(0, 8))
        self.input_canvas = tk.Canvas(input_frame, bg="#101418", highlightthickness=0)
        scroll_y = ttk.Scrollbar(input_frame, orient="vertical", command=self.input_canvas.yview)
        self.input_inner = ttk.Frame(self.input_canvas)
        self.input_inner.bind(
            "<Configure>", lambda event: self.input_canvas.configure(scrollregion=self.input_canvas.bbox("all"))
        )
        self.input_canvas.create_window((0, 0), window=self.input_inner, anchor="nw")
        self.input_canvas.configure(yscrollcommand=scroll_y.set)
        self.input_canvas.pack(side="left", fill="both", expand=True)
        scroll_y.pack(side="right", fill="y")

        self._build_input_header()

        output_frame = ttk.LabelFrame(body, text="Schedule Output", padding=10)
        output_frame.pack(side="right", fill="both", expand=True, padx=(8, 0))

        summary_frame = ttk.Frame(output_frame)
        summary_frame.pack(fill="x", pady=(0, 8))
        self.summary_var = tk.StringVar(value="No schedule has been run yet.")
        ttk.Label(summary_frame, textvariable=self.summary_var, wraplength=420, justify="left").pack(anchor="w")

        tree_frame = ttk.Frame(output_frame)
        tree_frame.pack(fill="both", expand=True)
        columns = ("start", "end", "task", "priority", "deadline", "status")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=12)
        for column, heading, width in [
            ("start", "Start", 70),
            ("end", "End", 70),
            ("task", "Task", 180),
            ("priority", "Priority", 80),
            ("deadline", "Deadline", 80),
            ("status", "Status", 90),
        ]:
            self.tree.heading(column, text=heading)
            self.tree.column(column, width=width, anchor="center")
        tree_scroll = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=tree_scroll.set)
        self.tree.pack(side="left", fill="both", expand=True)
        tree_scroll.pack(side="right", fill="y")

        report_frame = ttk.LabelFrame(output_frame, text="Detailed Report", padding=10)
        report_frame.pack(fill="both", expand=True, pady=(10, 0))
        self.result_text = tk.Text(report_frame, height=12, wrap="word", bg="#0b0f14", fg="#e8eef5", insertbackground="#e8eef5")
        report_scroll = ttk.Scrollbar(report_frame, orient="vertical", command=self.result_text.yview)
        self.result_text.configure(yscrollcommand=report_scroll.set)
        self.result_text.pack(side="left", fill="both", expand=True)
        report_scroll.pack(side="right", fill="y")

    def _build_input_header(self) -> None:
        for widget in self.input_inner.winfo_children():
            widget.destroy()

        header = ttk.Frame(self.input_inner)
        header.pack(fill="x", pady=(0, 6))
        widths = [26, 10, 10, 14, 10]
        labels = ["Task Name", "Priority", "Deadline", "Exec Time", "Profit"]
        for index, label in enumerate(labels):
            ttk.Label(header, text=label, width=widths[index], anchor="w").grid(row=0, column=index, padx=4, sticky="w")

    def _toggle_source(self) -> None:
        if self.source_var.get() == "sample":
            self.input_file_var.set("data/sample_tasks.json")
            self.status_var.set("Sample data selected. Click Run Schedule to generate the optimization report.")
        else:
            self.status_var.set("JSON file mode selected. Choose a file, then click Load JSON or Run Schedule.")

    def browse_file(self) -> None:
        path = filedialog.askopenfilename(
            title="Select task JSON file",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
        )
        if path:
            self.source_var.set("file")
            self.input_file_var.set(path)
            self.status_var.set(f"Selected input file: {path}")

    def load_sample_tasks(self) -> None:
        self.source_var.set("sample")
        self.input_file_var.set("data/sample_tasks.json")
        tasks = normalize_tasks(get_default_tasks())
        self.render_task_rows(tasks)
        self.status_var.set("Loaded built-in sample tasks.")

    def load_json_tasks(self) -> None:
        try:
            tasks = self._load_tasks_from_current_source()
            self.render_task_rows(tasks)
            self.status_var.set(f"Loaded {len(tasks)} tasks from JSON.")
        except Exception as exc:  # noqa: BLE001
            messagebox.showerror("Load error", str(exc))
            self.status_var.set(f"Load failed: {exc}")

    def render_task_rows(self, tasks: list[Task]) -> None:
        for widget in self.input_inner.winfo_children():
            widget.destroy()

        self.task_rows.clear()
        self._build_input_header()

        for row_index, task in enumerate(tasks, start=1):
            row = ttk.Frame(self.input_inner)
            row.pack(fill="x", pady=2)
            entries: dict[str, tk.Entry] = {}
            values = [task.name, str(task.priority), str(task.deadline), str(task.execution_time), str(task.profit)]
            for column, value in enumerate(values):
                entry = ttk.Entry(row, width=26 if column == 0 else 10)
                entry.insert(0, value)
                entry.grid(row=0, column=column, padx=4, sticky="we")
                entries[self.fields[column]] = entry
            self.task_rows.append(entries)

    def collect_tasks(self) -> list[Task]:
        raw_tasks: list[dict[str, Any]] = []
        for entries in self.task_rows:
            raw_tasks.append(
                {
                    "name": entries["name"].get().strip(),
                    "priority": int(entries["priority"].get().strip()),
                    "deadline": int(entries["deadline"].get().strip()),
                    "execution_time": int(entries["execution_time"].get().strip()),
                    "profit": int(entries["profit"].get().strip()),
                }
            )
        return normalize_tasks(raw_tasks)

    def _load_tasks_from_current_source(self) -> list[Task]:
        if self.source_var.get() == "sample":
            return normalize_tasks(get_default_tasks())

        input_path = Path(self.input_file_var.get().strip())
        if not input_path.exists():
            raise FileNotFoundError(f"Task file not found: {input_path}")

        return normalize_tasks(load_tasks_from_json(input_path))

    def run_schedule(self) -> None:
        try:
            if self.source_var.get() == "file":
                tasks = self._load_tasks_from_current_source()
                self.render_task_rows(tasks)
            else:
                tasks = self.collect_tasks()
            naive = naive_schedule(tasks)
            optimized = optimized_schedule(tasks)
            comparison = compare_results(naive, optimized)
            self.last_results = (tasks, naive, optimized, comparison)
            self._render_results(tasks, naive, optimized, comparison)
            self.status_var.set("Schedule computed successfully. You can now save reports.")
        except Exception as exc:  # noqa: BLE001
            messagebox.showerror("Scheduling error", str(exc))
            self.status_var.set(f"Schedule failed: {exc}")

    def _render_results(self, tasks: list[Task], naive, optimized, comparison: dict[str, Any]) -> None:
        if self.tree is None or self.result_text is None:
            return

        for item in self.tree.get_children():
            self.tree.delete(item)
        for slot in optimized.scheduled_tasks:
            self.tree.insert(
                "",
                "end",
                values=(slot.start_time, slot.end_time, slot.task.name, slot.task.priority, slot.task.deadline, slot.status),
            )

        self.summary_var.set(
            f"Tasks: {len(tasks)} | Optimized completed: {optimized.completed_count} | Missed: {optimized.missed_count} | Profit gain: {comparison['profit_gain']}"
        )

        report_lines = [
            "Optimized Schedule",
            "------------------",
            f"Completed: {optimized.completed_count}",
            f"Missed: {optimized.missed_count}",
            f"Total profit: {optimized.total_profit}",
            "",
            "Timeline:",
        ]
        for slot in optimized.scheduled_tasks:
            report_lines.append(
                f"{slot.start_time:>3} -> {slot.end_time:<3} | {slot.task.name:<24} | deadline={slot.task.deadline:<3} | {slot.status}"
            )
        report_lines.extend([
            "",
            "Comparison",
            "----------",
            f"Naive profit: {comparison['naive_profit']}",
            f"Optimized profit: {comparison['optimized_profit']}",
            f"Profit gain: {comparison['profit_gain']}",
            f"Naive missed: {comparison['naive_missed']}",
            f"Optimized missed: {comparison['optimized_missed']}",
        ])
        self.result_text.delete("1.0", tk.END)
        self.result_text.insert("1.0", "\n".join(report_lines))

    def save_reports(self) -> None:
        try:
            if not hasattr(self, "last_results"):
                self.run_schedule()
                if not hasattr(self, "last_results"):
                    return
            tasks, naive, optimized, comparison = self.last_results
            self.output_dir.mkdir(parents=True, exist_ok=True)
            write_schedule_csv(self.output_dir / "naive_schedule.csv", naive)
            write_schedule_csv(self.output_dir / "optimized_schedule.csv", optimized)
            write_comparison_csv(self.output_dir / "comparison.csv", comparison)
            write_text_report(self.output_dir / "schedule_report.txt", len(tasks), naive, optimized, comparison)
            messagebox.showinfo("Reports saved", f"Reports were saved to {self.output_dir.resolve()}")
            self.status_var.set(f"Reports saved to {self.output_dir.resolve()}")
        except Exception as exc:  # noqa: BLE001
            messagebox.showerror("Save error", str(exc))
            self.status_var.set(f"Save failed: {exc}")

    def run(self) -> None:
        self.root.mainloop()


def launch_gui() -> None:
    app = SchedulerGUI()
    app.run()
