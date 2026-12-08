"""Desktop task manager built with Tkinter."""

import calendar
import json
from datetime import datetime
import math
from pathlib import Path
import tkinter as tk
from tkinter import messagebox, ttk

from course_colors import COURSE_COLOR_MAP, get_course_color
from data_loader import add_task_to_json, load_tasks_from_json


TASKS_FILE = Path(__file__).with_name("tasks.json")


class WorkloadApp:
    def __init__(self, root):
        self.root = root
        self.ready = False
        self.root.title("ND Task Manager")
        self.root.geometry("1100x760")
        self.root.minsize(800, 600)
        self.root.configure(bg="#F7F8FC")
        self.calendar_month = (datetime.now().year, datetime.now().month)

        try:
            self.tasks = load_tasks_from_json(TASKS_FILE)
        except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError) as error:
            messagebox.showerror("Could not load tasks", str(error), parent=root)
            root.destroy()
            return

        self.ready = True
        self.style = ttk.Style(root)
        self.style.configure("Treeview", rowheight=32)
        self.style.configure("Treeview.Heading", font=("TkDefaultFont", 10, "bold"))

        header = ttk.Frame(root, padding=(24, 20, 24, 12))
        header.pack(fill="x")
        ttk.Label(header, text="ND Task Manager", font=("TkDefaultFont", 20, "bold")).pack(
            side="left"
        )
        ttk.Button(header, text="Tasks", command=self.show_tasks).pack(
            side="right", padx=(8, 0)
        )
        ttk.Button(header, text="Calendar", command=self.show_calendar).pack(
            side="right"
        )

        self.content = ttk.Frame(root, padding=(24, 8, 24, 24))
        self.content.pack(fill="both", expand=True)
        self.show_tasks()

    def _clear_content(self):
        for child in self.content.winfo_children():
            child.destroy()

    def _refresh_tasks(self):
        try:
            self.tasks = load_tasks_from_json(TASKS_FILE)
        except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError) as error:
            messagebox.showerror("Could not load tasks", str(error), parent=self.root)
            return False
        return True

    def show_tasks(self):
        self._clear_content()
        heading = ttk.Frame(self.content)
        heading.pack(fill="x", pady=(0, 14))
        ttk.Label(heading, text="My Tasks", font=("TkDefaultFont", 18, "bold")).pack(
            side="left"
        )
        ttk.Button(heading, text="Add task", command=self.show_add_task).pack(
            side="right"
        )

        columns = ("task", "course", "due", "urgency", "progress")
        table = ttk.Treeview(self.content, columns=columns, show="headings")
        table.heading("task", text="Task")
        table.heading("course", text="Course")
        table.heading("due", text="Due")
        table.heading("urgency", text="Urgency")
        table.heading("progress", text="Complete")
        table.column("task", width=380)
        table.column("course", width=130, stretch=False)
        table.column("due", width=190, stretch=False)
        table.column("urgency", width=110, anchor="center", stretch=False)
        table.column("progress", width=110, anchor="center", stretch=False)

        scrollbar = ttk.Scrollbar(self.content, orient="vertical", command=table.yview)
        table.configure(yscrollcommand=scrollbar.set)
        table.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        for task in sorted(self.tasks, key=lambda item: item.calc_urgency(), reverse=True):
            color = get_course_color(task.course_code)
            table.tag_configure(task.task_id, foreground=color)
            table.insert(
                "",
                "end",
                iid=task.task_id,
                values=(
                    task.title,
                    task.course_code,
                    task.due_date.strftime("%b %d, %Y %H:%M"),
                    f"{task.calc_urgency():.2f}",
                    f"{min(max(task.percent_complete, 0), 1):.0%}",
                ),
                tags=(task.task_id,),
            )

    def show_add_task(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Add a task")
        dialog.transient(self.root)
        dialog.resizable(False, False)
        dialog.grab_set()

        form = ttk.Frame(dialog, padding=20)
        form.pack(fill="both", expand=True)

        ttk.Label(form, text="Task name").grid(row=0, column=0, sticky="w", pady=6)
        title_entry = ttk.Entry(form, width=34)
        title_entry.grid(row=0, column=1, sticky="ew", pady=6)

        ttk.Label(form, text="Class").grid(row=1, column=0, sticky="w", pady=6)
        course_codes = sorted(code for code in COURSE_COLOR_MAP if code != "DEFAULT")
        course_picker = ttk.Combobox(
            form, values=course_codes, state="readonly", width=31
        )
        course_picker.grid(row=1, column=1, sticky="ew", pady=6)
        if course_codes:
            course_picker.current(0)

        now = datetime.now()
        ttk.Label(form, text="Due date (YYYY-MM-DD)").grid(
            row=2, column=0, sticky="w", pady=6
        )
        date_entry = ttk.Entry(form, width=34)
        date_entry.insert(0, now.strftime("%Y-%m-%d"))
        date_entry.grid(row=2, column=1, sticky="ew", pady=6)

        ttk.Label(form, text="Due time (HH:MM)").grid(
            row=3, column=0, sticky="w", pady=6
        )
        time_entry = ttk.Entry(form, width=34)
        time_entry.insert(0, "23:59")
        time_entry.grid(row=3, column=1, sticky="ew", pady=6)

        ttk.Label(form, text="Estimated hours").grid(
            row=4, column=0, sticky="w", pady=6
        )
        hours_entry = ttk.Entry(form, width=34)
        hours_entry.insert(0, "1.0")
        hours_entry.grid(row=4, column=1, sticky="ew", pady=6)

        def save_task():
            title = title_entry.get().strip()
            if not title:
                messagebox.showerror("Invalid task", "Enter a task name.", parent=dialog)
                return

            try:
                due_date = datetime.strptime(
                    f"{date_entry.get().strip()} {time_entry.get().strip()}",
                    "%Y-%m-%d %H:%M",
                )
                estimated_hours = float(hours_entry.get())
                if not math.isfinite(estimated_hours) or estimated_hours <= 0:
                    raise ValueError("Estimated hours must be a positive number.")
                if not course_picker.get():
                    raise ValueError("Choose a class.")
            except ValueError as error:
                messagebox.showerror("Invalid task details", str(error), parent=dialog)
                return

            try:
                add_task_to_json(
                    TASKS_FILE,
                    title,
                    course_picker.get(),
                    due_date,
                    estimated_hours,
                )
            except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError) as error:
                messagebox.showerror("Could not save task", str(error), parent=dialog)
                return

            if self._refresh_tasks():
                dialog.destroy()
                self.show_tasks()

        buttons = ttk.Frame(form)
        buttons.grid(row=5, column=0, columnspan=2, sticky="e", pady=(14, 0))
        ttk.Button(buttons, text="Cancel", command=dialog.destroy).pack(
            side="right", padx=(8, 0)
        )
        ttk.Button(buttons, text="Save task", command=save_task).pack(side="right")
        title_entry.focus_set()

    def show_calendar(self):
        self._clear_content()
        year, month = self.calendar_month
        navigation = ttk.Frame(self.content)
        navigation.pack(fill="x", pady=(0, 14))
        ttk.Button(navigation, text="‹ Previous", command=self._previous_month).pack(
            side="left"
        )
        ttk.Label(
            navigation,
            text=f"{calendar.month_name[month]} {year}",
            font=("TkDefaultFont", 18, "bold"),
        ).pack(side="left", expand=True)
        ttk.Button(navigation, text="Today", command=self._current_month).pack(
            side="right", padx=(8, 0)
        )
        ttk.Button(navigation, text="Next ›", command=self._next_month).pack(
            side="right"
        )

        grid = ttk.Frame(self.content)
        grid.pack(fill="both", expand=True)
        for column, weekday in enumerate(("Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat")):
            grid.columnconfigure(column, weight=1, uniform="weekday")
            ttk.Label(
                grid, text=weekday, anchor="center", font=("TkDefaultFont", 10, "bold")
            ).grid(row=0, column=column, sticky="ew", padx=2, pady=(0, 4))

        month_weeks = calendar.Calendar(firstweekday=6).monthdayscalendar(year, month)
        for row, week in enumerate(month_weeks, start=1):
            grid.rowconfigure(row, weight=1, uniform="week")
            for column, day_number in enumerate(week):
                cell = tk.Frame(
                    grid,
                    bg="white" if day_number else "#EEF0F5",
                    highlightbackground="#D9DEE8",
                    highlightthickness=1,
                    padx=6,
                    pady=5,
                )
                cell.grid(row=row, column=column, sticky="nsew", padx=2, pady=2)
                if not day_number:
                    continue

                date = datetime(year, month, day_number).date()
                tk.Label(
                    cell,
                    text=str(day_number),
                    bg=cell["bg"],
                    fg="#111827",
                    font=("TkDefaultFont", 10, "bold"),
                    anchor="w",
                ).pack(fill="x")

                day_tasks = sorted(
                    (task for task in self.tasks if task.due_date.date() == date),
                    key=lambda task: task.due_date,
                )
                for task in day_tasks:
                    tk.Label(
                        cell,
                        text=f"{task.due_date:%H:%M} {task.title}",
                        bg=cell["bg"],
                        fg=get_course_color(task.course_code),
                        anchor="w",
                        justify="left",
                        wraplength=125,
                    ).pack(fill="x", pady=(3, 0))

    def _change_month(self, offset):
        year, month = self.calendar_month
        month_index = year * 12 + month - 1 + offset
        self.calendar_month = (month_index // 12, month_index % 12 + 1)
        self.show_calendar()

    def _previous_month(self):
        self._change_month(-1)

    def _next_month(self):
        self._change_month(1)

    def _current_month(self):
        today = datetime.now()
        self.calendar_month = (today.year, today.month)
        self.show_calendar()


def main():
    root = tk.Tk()
    app = WorkloadApp(root)
    if app.ready:
        root.mainloop()


if __name__ == "__main__":
    main()
