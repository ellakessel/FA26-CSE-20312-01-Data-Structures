
""" min_heap.py Starter module for Multi-Class Visual Workload Canvas (CSE 20312 Final Project) """ 
from turtle import lt


def parent_index(i: int) -> int: 
    """Returns the parent node index for a 0-indexed binary heap."""
    if i <= 0:
        return 0
    return (i - 1) // 2

def left_child_index(i: int) -> int:
    """Returns the left child node index for a 0-indexed binary heap."""
    return 2 * i + 1

def right_child_index(i: int) ->int:
    """Returns the right child node index for a 0-indexed binary heap."""
    return 2 * i + 2

def calculate_urgency(hours_remaining: float, estimated_hours: float) ->float:
    """ Calculates the task urgency score. Lower score = higher priority (less time remaining relative to effort). """
    if estimated_hours <= 0:
        raise ValueError("Estimated hours must be greater than zero.")
    # Avoid zero division or negative values for past-due tasks
    effective_hours = max(hours_remaining, 0.1)
    return effective_hours / estimated_hours