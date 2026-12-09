"""
data_loader.py
Reads files and creates Task objects from the data.
Add or edits tasks in the JSON file.
Uses Urgency Score to prioritize tasks
"""

import json
import math
from datetime import datetime


class Task:
    def __init__(self, task_id, title, course_code, due_date, estimated_hours, percent_complete=0.0):
        self.task_id = task_id
        self.title = title
        self.course_code = course_code
        self.due_date = datetime.strptime(due_date, "%Y-%m-%d %H:%M")
        self.estimated_hours = float(estimated_hours)
        self.percent_complete = float(percent_complete)

    def calc_urgency(self, current_time=None):
        if current_time is None:
            current_time = datetime.now()

        hours_remaining = (self.due_date - current_time).total_seconds() / 3600.0
        hours_remaining = max(hours_remaining, 0.1)
        work_remaining = self.estimated_hours * (1.0 - self.percent_complete)

        return work_remaining / hours_remaining

    def is_completed(self):
        work_remaining = self.estimated_hours * (1.0 - self.percent_complete)
        return self.percent_complete >= 1.0 or work_remaining <= 0.0

    def __repr__(self):
        return f"Task({self.task_id}, {self.title}, {self.course_code}, {self.due_date}, {self.estimated_hours}, {self.percent_complete})"

def load_tasks_from_json(file_path):
    with open(file_path, 'r') as file:
        data = json.load(file)

    tasks = []
    for item in data:
        task = Task(
            task_id=item['task_id'],
            title=item['title'],
            course_code=item['course_code'],
            due_date=item['due_date'],
            estimated_hours=item['estimated_hours'],
            percent_complete=item.get('percent_complete', 0.0)
        )
        tasks.append(task)

    return tasks


def add_task_to_json(file_path, title, course_code, due_date, estimated_hours):
    with open(file_path, 'r') as file:
        data = json.load(file)

    existing_ids = {item['task_id'] for item in data}
    task_number = 1
    while f"T{task_number:02d}" in existing_ids:
        task_number += 1

    new_task = {
        "task_id": f"T{task_number:02d}",
        "title": title,
        "course_code": course_code,
        "due_date": due_date.strftime("%Y-%m-%d %H:%M"),
        "estimated_hours": float(estimated_hours),
        "percent_complete": 0.0
    }
    data.append(new_task)

    with open(file_path, 'w') as file:
        json.dump(data, file, indent=2)
        file.write('\n')


def update_task_progress(file_path, task_id, percent_complete):
    percent_complete = float(percent_complete)
    if not math.isfinite(percent_complete) or not 0.0 <= percent_complete <= 1.0:
        raise ValueError("Progress must be between 0 and 1.")

    with open(file_path, 'r') as file:
        data = json.load(file)

    for item in data:
        if item['task_id'] == task_id:
            item['percent_complete'] = percent_complete
            break
    else:
        raise KeyError(f"Task {task_id} was not found.")

    with open(file_path, 'w') as file:
        json.dump(data, file, indent=2)
        file.write('\n')
