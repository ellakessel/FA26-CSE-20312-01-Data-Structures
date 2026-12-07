"""
data_loader.py
Reads files and creates Task objects from the data.
Uses Urgency Scote to prioritize tasks in a Min-Heap.
"""

import json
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
