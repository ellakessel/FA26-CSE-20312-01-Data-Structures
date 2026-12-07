"""
course_colors.py

Maps course codes to colors for the Multi-Class Visual Workload Canvas.
"""

COURSE_COLOR_MAP = {
    "CSE20312": "#1f77b4",  # Blue
    "PHYS10320": "#17b381",  # Green
    "DEFAULT": "#7f7f7f"  # Gray
}


def get_course_color(course_code):
    # O(1) lookup average
    return COURSE_COLOR_MAP.get(
        course_code,
        COURSE_COLOR_MAP["DEFAULT"]
    )