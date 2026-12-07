"""
main.py
"""

from data_loader import load_tasks_from_json
from min_heap import MinHeap
from course_colors import get_course_color

def main():
    # Load tasks from JSON file
    tasks = load_tasks_from_json('tasks.json')

    # Create a MinHeap and insert tasks based on urgency score
    heap = MinHeap()
    completed_tasks = []

    for task in tasks:
        if task.is_completed():
            completed_tasks.append(task)
        else:
            urgency_score = task.calc_urgency()
            heap.push(urgency_score, task)

    # Display tasks in order of urgency
    print("Tasks in order of urgency:")
    while not heap.is_empty():
        urgency_score, task = heap.pop_min()
        course_colors = get_course_color(task.course_code)
        print(f"Urgency Score: {urgency_score:.2f}, Task: {task.title}, Course: {task.course_code}, Color: {course_colors}")
        
if __name__ == "__main__":
    main()
