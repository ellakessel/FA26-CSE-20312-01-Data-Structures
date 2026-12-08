import json
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from data_loader import add_task_to_json, load_tasks_from_json


class TestAddTaskToJson(unittest.TestCase):
    def test_adds_task_with_unused_id_and_loadable_fields(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            tasks_path = Path(temp_dir) / "tasks.json"
            tasks_path.write_text(json.dumps([
                {
                    "task_id": task_id,
                    "title": "Existing task",
                    "course_code": "CSE20312",
                    "due_date": "2026-12-01 12:00",
                    "estimated_hours": 1.0
                }
                for task_id in ("T01", "T03")
            ]))

            add_task_to_json(
                tasks_path,
                "Project draft",
                "CSE20312",
                datetime(2026, 12, 20, 23, 59),
                2.5
            )

            tasks = load_tasks_from_json(tasks_path)

        self.assertEqual(len(tasks), 3)
        self.assertEqual(tasks[-1].task_id, "T02")
        self.assertEqual(tasks[-1].title, "Project draft")
        self.assertEqual(tasks[-1].course_code, "CSE20312")
        self.assertEqual(tasks[-1].due_date, datetime(2026, 12, 20, 23, 59))
        self.assertEqual(tasks[-1].estimated_hours, 2.5)
        self.assertEqual(tasks[-1].percent_complete, 0.0)


if __name__ == "__main__":
    unittest.main()
