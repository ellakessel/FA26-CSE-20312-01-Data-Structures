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


if __name__ == '__main__':
    unittest.main()