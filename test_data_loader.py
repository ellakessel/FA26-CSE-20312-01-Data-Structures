import json
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from data_loader import add_task_to_json, load_tasks_from_json, update_task_progress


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


class TestUpdateTaskProgress(unittest.TestCase):
    def test_updates_persisted_progress_and_completion_state(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            tasks_path = Path(temp_dir) / "tasks.json"
            tasks_path.write_text(json.dumps([{
                "task_id": "T01",
                "title": "Project draft",
                "course_code": "CSE20312",
                "due_date": "2026-12-20 23:59",
                "estimated_hours": 2.0,
                "percent_complete": 0.0,
            }]))

            update_task_progress(tasks_path, "T01", 0.75)
            in_progress = load_tasks_from_json(tasks_path)[0]
            self.assertEqual(in_progress.percent_complete, 0.75)
            self.assertFalse(in_progress.is_completed())

            update_task_progress(tasks_path, "T01", 1.0)
            completed = load_tasks_from_json(tasks_path)[0]
            self.assertTrue(completed.is_completed())

    def test_rejects_out_of_range_progress(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            tasks_path = Path(temp_dir) / "tasks.json"
            tasks_path.write_text("[]")

            with self.assertRaises(ValueError):
                update_task_progress(tasks_path, "T01", 1.1)


if __name__ == "__main__":
    unittest.main()
