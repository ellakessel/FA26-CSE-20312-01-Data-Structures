"""Desktop task manager built with Tkinter."""

import calendar
import json
from datetime import datetime
import math
from pathlib import Path
import tkinter as tk
from tkinter import messagebox, ttk

from course_colors import COURSE_COLOR_MAP, get_course_color
from data_loader import add_task_to_json, load_tasks_from_json, update_task_progress
from min_heap import MinHeap


TASKS_FILE = Path(__file__).with_name("tasks.json")
ICON_FILE = Path(__file__).parent / "assets" / "nd_task_manager_icon.png"


class WorkloadApp:
    #initializes window and sets up task view
    def __init__(self, root):
        self.root = root
        self.ready = False
        self.root.title("ND Task Manager")
        self.root.geometry("1100x760")
        self.root.minsize(800, 600)
        self.root.configure(bg="#EDF2F4")
        self.calendar_month = (datetime.now().year, datetime.now().month)
        #keep completed tasks collapsed by default
        self.completed_tasks_expanded = False
        #loads icon
        try:
            self.app_icon = tk.PhotoImage(file=str(ICON_FILE))
            self.title_icon = self.app_icon.subsample(2, 2)
            self.root.iconphoto(True, self.app_icon)
        except tk.TclError as error:
            messagebox.showerror("Could not load app icon", str(error), parent=root)
            root.destroy()
            return
        #loads tasks from json file
        try:
            self.tasks = load_tasks_from_json(TASKS_FILE)
        except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError) as error:
            messagebox.showerror("Could not load tasks", str(error), parent=root)
            root.destroy()
            return

        self.ready = True
        #sets up header and content frames
        header = ttk.Frame(root, padding=(24, 20, 24, 12))
        header.pack(fill="x")
        title_box = tk.Frame(
            header,
            bg="white",
            padx=12,
            pady=8,
            highlightbackground="#D9DEE8",
            highlightthickness=1,
        )
        title_box.pack(side="left")
        tk.Label(title_box, image=self.title_icon, bg="white").pack(
            side="left", padx=(0, 10)
        )
        tk.Label(
            title_box,
            text="ND Task Manager",
            bg="white",
            fg="#24027A",
            font=("TkDefaultFont", 20, "bold"),
        ).pack(side="left")
        ttk.Button(header, text="Tasks", command=self.show_tasks).pack(
            side="right", padx=(8, 0)
        )
        ttk.Button(header, text="Calendar", command=self.show_calendar).pack(
            side="right"
        )

        self.content = ttk.Frame(root, padding=(24, 8, 24, 24))
        self.content.pack(fill="both", expand=True)
        #calls show_tasks to display tasks on the GUI
        self.show_tasks()

    #removes current window
    def _clear_content(self):
        for child in self.content.winfo_children():
            child.destroy()

    #refreshes tasks from the JSON file for after edits
    def _refresh_tasks(self):
        try:
            self.tasks = load_tasks_from_json(TASKS_FILE)
        except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError) as error:
            messagebox.showerror("Could not load tasks", str(error), parent=self.root)
            return False
        return True

    #draws tasks lists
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

        task_canvas = tk.Canvas(self.content, highlightthickness=0, bg="#EDF2F4")
        scrollbar = ttk.Scrollbar(
            self.content, orient="vertical", command=task_canvas.yview
        )
        task_canvas.configure(yscrollcommand=scrollbar.set)
        task_canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        task_list = tk.Frame(task_canvas, bg="#EDF2F4")
        task_window = task_canvas.create_window(
            (0, 0), window=task_list, anchor="nw"
        )
        task_list.bind(
            "<Configure>",
            lambda _event: task_canvas.configure(
                scrollregion=task_canvas.bbox("all")
            ),
        )
        task_canvas.bind(
            "<Configure>",
            lambda event: task_canvas.itemconfigure(task_window, width=event.width),
        )

        #sorts between completed and non-completed
        task_heap = MinHeap()
        completed_tasks = []
        for task in self.tasks:
            if task.is_completed():
                completed_tasks.append(task)
            else:
                task_heap.push(task.calc_urgency(), task)

        active_tasks = []
        while not task_heap.is_empty():
            _, task = task_heap.pop_min()
            active_tasks.append(task)
        active_tasks.reverse()

        #draws task cards based on course color and urgency score
        def add_task_card(task, parent):
            course_color = get_course_color(task.course_code)
            task_block = tk.Frame(
                parent,
                bg="white",
                relief="raised",
                borderwidth=2,
                highlightbackground=course_color,
                highlightthickness=2,
                padx=10,
                pady=8,
            )
            task_block.pack(fill="x", pady=(0, 8), padx=2)

            title_row = tk.Frame(task_block, bg="white")
            title_row.pack(fill="x")
            tk.Label(
                title_row,
                text=task.title,
                bg="white",
                fg="#24027A",
                anchor="w",
                font=("TkDefaultFont", 11, "bold"),
            ).pack(side="left", fill="x", expand=True)
            tk.Label(
                title_row,
                text=task.course_code,
                bg="white",
                fg=course_color,
                anchor="e",
                font=("TkDefaultFont", 9, "bold"),
            ).pack(side="right", padx=(8, 0))

            details = (
                f"Due {task.due_date:%b %d, %Y %H:%M}"
                f"  ·  Urgency {task.calc_urgency():.2f}"
                f"  ·  Complete {min(max(task.percent_complete, 0), 1):.0%}"
            )
            tk.Label(
                task_block,
                text=details,
                bg="white",
                fg="#4B5563",
                anchor="w",
                font=("TkDefaultFont", 9),
            ).pack(fill="x", pady=(4, 0))

            progress_row = ttk.Frame(task_block)
            progress_row.pack(fill="x", pady=(8, 0))
            ttk.Label(progress_row, text="Progress (%)").pack(side="left")
            progress_value = tk.StringVar(
                value=f"{min(max(task.percent_complete * 100, 0), 100):g}"
            )
            ttk.Spinbox(
                progress_row,
                from_=0,
                to=100,
                increment=1,
                textvariable=progress_value,
                width=6,
            ).pack(side="left", padx=(6, 8))
            ttk.Button(
                progress_row,
                text="Update",
                command=lambda: self._save_task_progress(
                    task.task_id, progress_value.get()
                ),
            ).pack(side="left")
            #complete task button only shows for non-completed tasks
            if not task.is_completed():
                ttk.Button(
                    progress_row,
                    text="Complete task",
                    command=lambda: self._save_task_progress(task.task_id, "100"),
                ).pack(side="right")

        for task in active_tasks:
            add_task_card(task, task_list)

        if not active_tasks:
            ttk.Label(task_list, text="No active tasks.").pack(
                anchor="w", pady=(0, 12)
            )

        completed_section = ttk.Frame(task_list)
        completed_section.pack(fill="x", pady=(8, 0))
        completed_label = (
            "Completed tasks"
            f" ({len(completed_tasks)})"
            f" {'▾' if self.completed_tasks_expanded else '▸'}"
        )
        ttk.Button(
            completed_section,
            text=completed_label,
            command=self._toggle_completed_tasks,
        ).pack(fill="x")

        if self.completed_tasks_expanded:
            for task in completed_tasks:
                add_task_card(task, completed_section)

    def _toggle_completed_tasks(self):
        self.completed_tasks_expanded = not self.completed_tasks_expanded
        self.show_tasks()

    def _save_task_progress(self, task_id, percent_text):
        try:
            percent = float(percent_text)
            if not math.isfinite(percent) or not 0 <= percent <= 100:
                raise ValueError("Progress must be between 0 and 100.")
            update_task_progress(TASKS_FILE, task_id, percent / 100)
        except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError) as error:
            messagebox.showerror("Could not update progress", str(error), parent=self.root)
            return

        if self._refresh_tasks():
            self.show_tasks()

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
                    fg="#24027A",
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
