# FA26-CSE-20312-01-Data-Structures
## ND Task Manager
## Run the desktop app

Run `python3 main.py` from the project directory in a desktop environment. The
app opens a window with a task list, an add-task form, and a calendar. Tasks are
saved in `tasks.json`. 

## Adding Task

Open **Tasks**, select **Add task**, and enter the task name, class, due date,
due time, and estimated hours. New tasks appear in the task list and calendar. Updating progress updates the minheap. Completing a task, or when progress reaches 100%, transfers tasks to the completed task dropdown. Urgency score depends on time remaining and estimated hours.

## File Overview
*app.py* desktop task manager built with Tkinter. Bulk of the project

*course_colors.py* Maps course codes to colors for display in the GUI.

*min_heap.py* bootstrap project custom Min-Heap implementation

*data_loader.py* Reads files and creates Task objects from the data. Add or edits tasks in the JSON file. Uses Urgency Score to prioritize tasks

*main.py* launches the desktop manager
