from html import escape
import calendar
from datetime import datetime, time

import streamlit as st
from data_loader import add_task_to_json, load_tasks_from_json
from min_heap import MinHeap
from course_colors import COURSE_COLOR_MAP, get_course_color

# -------------------------
# PAGE CONFIGURATION
# -------------------------

st.set_page_config(
    page_title="Workload Canvas",
    layout="wide"
)

# -------------------------
# CUSTOM STYLING
# -------------------------

st.markdown("""
<style>
    .stApp {
        background-color: #F7F8FC;
    }

    h1, h2, h3, h4, h5, h6,
    [data-testid="stHeading"] h1,
    [data-testid="stHeading"] h2,
    [data-testid="stHeading"] h3,
    .stApp h1,
    .stApp h2,
    .stApp h3 {
        color: #24324A !important;
    }

    div[data-testid="stMetric"] {
        background-color: white;
        padding: 20px;
        border-radius: 12px;
        border: 1px solid #E5E7EB;
    }
</style>
""", unsafe_allow_html=True)

# SIDEBAR

st.sidebar.title("ND Task Manager")
st.sidebar.caption("Academic workspace")

page = st.sidebar.radio(
    "Navigation",
    ["Dashboard", "My Tasks", "Calendar", "Analytics"]
)

# LOAD TASKS
@st.cache_data
def get_tasks():
    return load_tasks_from_json("tasks.json")

tasks = get_tasks()

# Dashboard page

if page == "Dashboard":

    st.title("Fall Semester Overview")
    st.write("Here's what's happening with your workload.")

    completed = [t for t in tasks if t.is_completed()]
    remaining = [t for t in tasks if not t.is_completed()]

    # Summary metrics
    col1, col2, col3 = st.columns(3)

    col1.metric("Total Assignments", len(tasks))
    col2.metric("Completed", len(completed))
    col3.metric("Remaining", len(remaining))

    st.divider()

    # Priority section
    st.subheader("Highest Priority Tasks")

    heap = MinHeap()

    for task in remaining:
        heap.push(task.calc_urgency(), task)

    count = 0

    while not heap.is_empty() and count < 5:

        urgency, task = heap.pop_min()

        with st.container(border=True):
            col1, col2 = st.columns([3, 1])

            with col1:
                st.markdown(f"**{task.title}**")
                st.caption(task.course_code)

            st.progress(min(max(task.percent_complete, 0), 1))

        count += 1

# My tasks

elif page == "My Tasks":

    st.title("My To-Do Stack")
    st.write("Your most urgent assignments are at the top.")

    with st.expander("Add a task", expanded=False):
        with st.form("add_task_form"):
            title = st.text_input("Task name")
            course_code = st.selectbox(
                "Class",
                sorted(
                    code for code in COURSE_COLOR_MAP
                    if code != "DEFAULT"
                )
            )
            due_date = st.date_input("Due date")
            due_time = st.time_input("Due time", value=time(23, 59))
            estimated_hours = st.number_input(
                "Estimated hours",
                min_value=0.25,
                value=1.0,
                step=0.25
            )
            submitted = st.form_submit_button("Add task")

        if submitted:
            if not title.strip():
                st.error("Enter a task name.")
            else:
                add_task_to_json(
                    "tasks.json",
                    title.strip(),
                    course_code,
                    datetime.combine(due_date, due_time),
                    estimated_hours
                )
                get_tasks.clear()
                st.success("Task added.")
                st.rerun()

    remaining_tasks = sorted(
        (
            (task, task.calc_urgency())
            for task in tasks
            if not task.is_completed()
        ),
        key=lambda item: item[1],
        reverse=True
    )
    completed_tasks = [
        task for task in tasks if task.is_completed()
    ]

    if not tasks:
        st.info("You don't have any assignments yet.")
    else:
        for position, (task, urgency) in enumerate(remaining_tasks, start=1):
            course_color = get_course_color(task.course_code)
            progress = min(max(task.percent_complete, 0), 1)

            st.markdown(
                f"""
                <div style="
                    background: {course_color}14;
                    border: 1px solid {course_color}55;
                    border-left: 8px solid {course_color};
                    border-radius: 12px;
                    padding: 18px 22px;
                    margin: 12px 0;
                ">
                    <div style="color: {course_color}; font-weight: 700;">
                        #{position} · {escape(task.course_code)} ·
                        Urgency {urgency:.2f}
                    </div>
                    <div style="
                        color: #24324A;
                        font-size: 1.2rem;
                        font-weight: 700;
                        margin: 6px 0;
                    ">{escape(task.title)}</div>
                    <div style="color: #596579;">
                        Due {task.due_date.strftime("%b %d, %Y")} ·
                        {task.estimated_hours:g} estimated hours ·
                        {progress * 100:.0f}% complete
                    </div>
                    <div style="
                        background: #FFFFFF;
                        border-radius: 999px;
                        height: 8px;
                        margin-top: 12px;
                        overflow: hidden;
                    ">
                        <div style="
                            background: {course_color};
                            height: 100%;
                            width: {progress * 100:.0f}%;
                        "></div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

        if completed_tasks:
            st.subheader("Completed")
            for task in completed_tasks:
                course_color = get_course_color(task.course_code)
                st.markdown(
                    f"""
                    <div style="
                        background: #F3F4F6;
                        border-left: 6px solid {course_color};
                        border-radius: 10px;
                        padding: 14px 18px;
                        margin: 10px 0;
                        color: #596579;
                    ">
                        <strong>{escape(task.title)}</strong>
                        <span> · {escape(task.course_code)} · Completed</span>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

# Calendar page

elif page == "Calendar":
    st.title("Assignment Calendar")
    st.write("View assignments by their due date.")

    if "calendar_month" not in st.session_state:
        today = datetime.now()
        st.session_state.calendar_month = (today.year, today.month)

    year, month = st.session_state.calendar_month

    col_prev, col_today, col_next = st.columns([1, 1, 1])
    with col_prev:
        if st.button("‹ Previous", use_container_width=True):
            month_index = year * 12 + month - 1
            month_index -= 1
            st.session_state.calendar_month = (
                month_index // 12,
                month_index % 12 + 1
            )
            st.rerun()
    with col_today:
        if st.button("Today", use_container_width=True):
            today = datetime.now()
            st.session_state.calendar_month = (today.year, today.month)
            st.rerun()
    with col_next:
        if st.button("Next ›", use_container_width=True):
            month_index = year * 12 + month - 1
            month_index += 1
            st.session_state.calendar_month = (
                month_index // 12,
                month_index % 12 + 1
            )
            st.rerun()

    st.subheader(calendar.month_name[month] + f" {year}")

    st.markdown("""
    <style>
        .calendar-weekdays, .calendar-week {
            display: grid;
            grid-template-columns: repeat(7, minmax(0, 1fr));
            gap: 6px;
        }
        .calendar-weekdays {
            margin-bottom: 6px;
            color: #596579;
            font-weight: 700;
            text-align: center;
        }
        .calendar-week {
            margin-bottom: 6px;
        }
        .calendar-day, .calendar-empty {
            min-height: 118px;
            border-radius: 10px;
            padding: 8px;
            background: white;
            border: 1px solid #E5E7EB;
            overflow: hidden;
        }
        .calendar-empty {
            background: #F2F4F8;
            border-color: #F2F4F8;
        }
        .calendar-day.today {
            border: 2px solid #1f77b4;
        }
        .calendar-date {
            color: #24324A;
            font-weight: 700;
            margin-bottom: 6px;
        }
        .calendar-event {
            border-left: 4px solid;
            border-radius: 5px;
            padding: 5px 6px;
            margin: 4px 0;
            font-size: 0.78rem;
            line-height: 1.2;
            background: #F7F8FC;
        }
    </style>
    """, unsafe_allow_html=True)

    weekdays = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
    st.markdown(
        '<div class="calendar-weekdays">' +
        "".join(f"<div>{day}</div>" for day in weekdays) +
        "</div>",
        unsafe_allow_html=True
    )

    today = datetime.now().date()
    month_calendar = calendar.Calendar(firstweekday=6).monthdatescalendar(year, month)

    for week in month_calendar:
        cells = []
        for day in week:
            if day.month != month:
                cells.append('<div class="calendar-empty"></div>')
                continue

            day_tasks = sorted(
                (task for task in tasks if task.due_date.date() == day),
                key=lambda task: task.due_date
            )
            today_class = " today" if day == today else ""
            events = []

            for task in day_tasks:
                course_color = get_course_color(task.course_code)
                events.append(
                    '<div class="calendar-event" '
                    f'style="border-left-color:{course_color};">'
                    f'<strong>{escape(task.title)}</strong><br>'
                    f'{escape(task.course_code)}'
                    "</div>"
                )

            cells.append(
                f'<div class="calendar-day{today_class}">'
                f'<div class="calendar-date">{day.day}</div>'
                + "".join(events) +
                "</div>"
            )

        st.markdown(
            '<div class="calendar-week">' +
            "".join(cells) +
            "</div>",
            unsafe_allow_html=True
        )

# -------------------------
# ANALYTICS
# -------------------------

elif page == "Analytics":

    st.title("Workload Analytics")

    st.subheader("Assignments by Course")

    course_counts = {}

    for task in tasks:
        course_counts[task.course_code] = (
            course_counts.get(task.course_code, 0) + 1
        )

    if course_counts:
        st.bar_chart(course_counts)

    st.subheader("Completion Overview")

    if tasks:
        st.bar_chart({
            "Assignments": {
                "Completed": len([
                    t for t in tasks if t.is_completed()
                ]),
                "Remaining": len([
                    t for t in tasks if not t.is_completed()
                ])
            }
        })
