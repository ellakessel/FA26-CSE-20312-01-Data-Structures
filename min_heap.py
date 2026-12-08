"""
min_heap.py
custom Min-Heap implentation
"""

def parent_index(i: int) -> int: 
    if i <= 0:
        return 0
    return (i - 1) // 2

def left_child_index(i: int) -> int:
    return 2 * i + 1

def right_child_index(i: int) ->int:
    return 2 * i + 2

def calculate_urgency(estimated_hours: float, percent_complete: float, hours_remaining: float) -> float:
    work_remaining = float(estimated_hours) * (1.0 - float(percent_complete))
    hours_remaining = max(float(hours_remaining), 0.1)
    return work_remaining / hours_remaining

class MinHeap:
    def __init__(self):
        self.heap = []

    def is_empty(self) -> bool:
        return len(self.heap) == 0

    def peek(self):
        if self.is_empty():
            raise IndexError("Heap is empty.")
        return self.heap[0]

    def push(self, urgency_score: float, task):
        self.heap.append((urgency_score, task))
        self._percolate_up(len(self.heap) - 1)

    def pop_min(self):
        if self.is_empty():
            raise IndexError("Heap is empty.")
        min_item = self.heap[0]
        last_item = self.heap.pop()
        if self.heap:
            self.heap[0] = last_item
            self._percolate_down(0)
        return min_item

    def _percolate_up(self, index: int):
        while index > 0:
            parent = parent_index(index)
            if self.heap[index][0] < self.heap[parent][0]:
                self.heap[index], self.heap[parent] = self.heap[parent], self.heap[index]
                index = parent
            else:
                break

    def _percolate_down(self, index: int):
        while True:
            left_child = left_child_index(index)
            right_child = right_child_index(index)
            smallest = index

            if (left_child < len(self.heap) and
                    self.heap[left_child][0] < self.heap[smallest][0]):
                smallest = left_child

            if (right_child < len(self.heap) and
                    self.heap[right_child][0] < self.heap[smallest][0]):
                smallest = right_child

            if smallest != index:
                self.heap[index], self.heap[smallest] = self.heap[smallest], self.heap[index]
                index = smallest
            else:
                break