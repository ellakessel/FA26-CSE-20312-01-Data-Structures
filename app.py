
from html import escape

import streamlit as st
from data_loader import load_tasks_from_json
from min_heap import MinHeap
from course_colors import get_course_color

# -------------------------
# PAGE CONFIGURATION
# -------------------------

st.set_page_config(
    page_title="Workload Canvas",
    page_icon="📚",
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

    h1, h2, h3 {
        color: #24324A;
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

st.sidebar.title("📚 Workload Canvas")
st.sidebar.caption("Your academic workspace")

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

    st.title("Good afternoon! 👋")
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
    st.subheader("🔥 Highest Priority Tasks")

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

            with col2:
                st.metric("Urgency", f"{urgency:.2f}")

            st.progress(min(max(task.percent_complete, 0), 1))

        count += 1

# My tasks

elif page == "My Tasks":

    st.title("My To-Do Stack")
    st.write("Your most urgent assignments are at the top.")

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
    st.write("Your upcoming deadlines.")

    upcoming = sorted(tasks, key=lambda t: t.due_date)

    for task in upcoming:
        st.write(
            f"📅 **{task.due_date.strftime('%b %d')}** — "
            f"{task.title} ({task.course_code})"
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
