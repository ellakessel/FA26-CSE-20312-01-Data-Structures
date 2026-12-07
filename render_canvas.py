"""
render_canvas.py

Visual rendering engine for Multi-Class Visual Workload Canvas using Matplotlib.
"""
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from datetime import datetime
from course_colors import get_course_color


def render_workload_canvas(
    tasks_by_day,
    dates_list,
    output_filename="workload_canvas.png"
):
    """
    Renders a daily workload grid of task cards.

    tasks_by_day: dict mapping date strings ("YYYY-MM-DD") to lists of Task
                  objects sorted from highest priority to lowest priority.

    dates_list: sorted list of date strings representing the X-axis columns.

    output_filename: file path where the generated PNG image will be saved.
    """

    if not dates_list:
        print("No active dates to render.")
        return

    fig, ax = plt.subplots(figsize=(12, 7))

    # Uniform card dimensions and gap spacing
    CARD_WIDTH = 0.7
    CARD_HEIGHT = 0.8
    VERTICAL_GAP = 0.2

    max_y_slots = 0

    # Draw columns day by day
    for col_idx, date_str in enumerate(dates_list):

        day_tasks = tasks_by_day.get(date_str, [])

        max_y_slots = max(max_y_slots, len(day_tasks))
        num_tasks = len(day_tasks)

        # Rank 0 (most urgent from MinHeap) is placed at the top
        # of the column
        for rank, task in enumerate(day_tasks):

            x_pos = col_idx - (CARD_WIDTH / 2)

            y_pos = (
                (num_tasks - 1 - rank)
                * (CARD_HEIGHT + VERTICAL_GAP)
            )

            # 1. Fetch course hex color from Hash Table (O(1) lookup)
            color = get_course_color(task.course_code)

            # 2. Draw uniform card rectangle
            rect = patches.Rectangle(
                (x_pos, y_pos),
                CARD_WIDTH,
                CARD_HEIGHT,
                linewidth=1.5,
                edgecolor="black",
                facecolor=color,
                alpha=0.85
            )

            ax.add_patch(rect)

            # 3. Centered text overlay (Course, Title, Hours, % Complete)
            pct_done = int(
                getattr(task, 'percent_complete', 0.0) * 100
            )

            label_text = (
                f"{task.course_code}\n"
                f"{task.title}\n"
                f"({task.estimated_hours}h | {pct_done}% done)"
            )

            ax.text(
                col_idx,
                y_pos + (CARD_HEIGHT / 2),
                label_text,
                color="white",
                weight="bold",
                fontsize=8,
                ha="center",
                va="center",
                multialignment="center"
            )

    # Configure X-axis date headers (e.g., "Mon 12/04")
    ax.set_xticks(range(len(dates_list)))

    formatted_labels = [
        datetime.strptime(d, "%Y-%m-%d").strftime("%a %m/%d")
        for d in dates_list
    ]

    ax.set_xticklabels(
        formatted_labels,
        fontsize=11,
        weight="bold"
    )

    # Configure Y-axis and Titles
    ax.set_yticks([])

    ax.set_ylabel(
        "Priority Position (Highest Urgency at Top)",
        fontsize=11,
        labelpad=15
    )

    ax.set_title(
        "Multi-Class Daily Workload Canvas",
        fontsize=14,
        weight="bold",
        pad=15
    )

    # Boundaries and clean styling
    ax.set_xlim(-0.8, len(dates_list) - 0.2)

    ax.set_ylim(
        -0.5,
        max(max_y_slots * (CARD_HEIGHT + VERTICAL_GAP), 1) + 0.5
    )

    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_visible(False)

    ax.grid(axis='x', linestyle='--', alpha=0.5)

    plt.tight_layout()

    plt.savefig(output_filename, dpi=300)

    plt.close()

    print(
        f"Workload Canvas successfully rendered and saved to '{output_filename}'!"
    )