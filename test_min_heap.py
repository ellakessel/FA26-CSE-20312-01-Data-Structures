import unittest
from min_heap import parent_index, left_child_index, right_child_index, calculate_urgency

from datetime import datetime

from data_loader import Task
from min_heap import MinHeap, parent_index, left_child_index, right_child_index, calculate_urgency


class TestMinHeapUtils(unittest.TestCase):
    def test_parent_index(self):
        """Test parent index calculation."""
        self.assertEqual(parent_index(1), 0)
        self.assertEqual(parent_index(2), 0)
        self.assertEqual(parent_index(3), 1)
        self.assertEqual(parent_index(4), 1)

    def test_child_indices(self):
        """Test left and right child index calculations."""
        self.assertEqual(left_child_index(0), 1)
        self.assertEqual(right_child_index(0), 2)
        self.assertEqual(left_child_index(1), 3)
        self.assertEqual(right_child_index(1), 4)


class TestTaskPriority(unittest.TestCase):
    def test_progress_change_reorders_heap_priority(self):
        current_time = datetime(2026, 12, 1)
        tasks = [
            Task("T01", "Larger task", "CSE20312", "2026-12-02 00:00", 8.0),
            Task("T02", "Smaller task", "CSE20312", "2026-12-02 00:00", 4.0),
        ]

        def descending_priority():
            heap = MinHeap()
            for task in tasks:
                heap.push(task.calc_urgency(current_time), task)
            ordered = []
            while not heap.is_empty():
                _, task = heap.pop_min()
                ordered.append(task.task_id)
            return list(reversed(ordered))

        self.assertEqual(descending_priority(), ["T01", "T02"])

        tasks[0].percent_complete = 0.75
        self.assertEqual(descending_priority(), ["T02", "T01"])


if __name__ == '__main__':
    unittest.main()