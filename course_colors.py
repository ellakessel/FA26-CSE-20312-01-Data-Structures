"""
course_colors.py

Maps course codes to colors for display in the GUI.
"""

COURSE_COLOR_MAP = {
    "CSE20312": "#1f77b4",  # Blue
    "PHYS10320": "#17b381", #green
    "ACMS20620": "#e365e1", #pink
    "CSE20110": "#ff7f0e", #orange
    "EG40421": "#ff360e",  # red
    "DEFAULT": "#7f7f7f"  # Gray
}


def get_course_color(course_code):
    # O(1) lookup average
    return COURSE_COLOR_MAP.get(
        course_code,
        COURSE_COLOR_MAP["DEFAULT"]
    )