import unittest
from min_heap import parent_index, left_child_index, right_child_index, calculate_urgency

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

    def test_calculate_urgency_valid(self):
        """Test normal urgency score calculation."""
        # 10 hours left for a 5-hour task -> score = 2.0
        self.assertAlmostEqual(calculate_urgency(10.0, 5.0), 2.0)
        # 2 hours left for a 4-hour task -> score = 0.5 (more urgent!)
        self.assertAlmostEqual(calculate_urgency(2.0, 4.0), 0.5)

    def test_calculate_urgency_invalid_hours(self):
        """Test exception handling for non-positive estimated hours."""
        with self.assertRaises(ValueError):
            calculate_urgency(10.0, 0.0)

if __name__ == '__main__':
    unittest.main()