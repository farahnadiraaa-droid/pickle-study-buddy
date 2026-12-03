
import streamlit as st
import json
from pathlib import Path
from datetime import date, datetime
import base64
# ----------------------------
# PAGE SETTINGS
# ----------------------------

st.set_page_config(
    page_title="Pickle Study Buddy",
    page_icon="pickle_face_home.png",
    layout="wide"
)
def get_image_base64(image_path):
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode()
# ----------------------------
# CUSTOM DESIGN
# ----------------------------

st.markdown("""
<style>
.stApp {
    background-color: #F5F7EF;
    color: #34483A;
}

section[data-testid="stSidebar"] {
    background-color: #E3EBDD;
}

h1, h2, h3 {
    color: #34483A;
}

div[data-testid="stMetric"] {
    background-color: #FFFFFF;
    border: 1px solid #DCE6D5;
    padding: 20px;
    border-radius: 18px;
}

.stButton button {
    background-color: #789675;
    color: white;
    border-radius: 12px;
    border: none;
}

.stButton button:hover {
    background-color: #587755;
    color: white;
}

.pickle-card {
    background-color: #FFFFFF;
    padding: 25px;
    border-radius: 20px;
    border: 1px solid #DCE6D5;
    margin-bottom: 15px;
}

.pickle-banner {
    background-color: #DCE8D5;
    padding: 30px;
    border-radius: 25px;
}

</style>
""", unsafe_allow_html=True)

# ----------------------------
# ASSIGNMENT STORAGE
# ----------------------------

DATA_FILE = Path(__file__).parent / "assignments.json"

def load_assignments():
    if DATA_FILE.exists():
        try:
            return json.loads(DATA_FILE.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return []
    return []

def save_assignments():
    DATA_FILE.write_text(
        json.dumps(st.session_state.assignments, indent=4),
        encoding="utf-8"
    )

if "assignments" not in st.session_state:
    st.session_state.assignments = load_assignments()

assignments = st.session_state.assignments

# ----------------------------
# SIDEBAR
# ----------------------------

pickle_image = get_image_base64("pickle_face_home.png")

st.sidebar.markdown(
    f"""
    <h3 style="display:flex; align-items:center; gap:10px;">
        <img src="data:image/png;base64,{pickle_image}" width="35">
        Pickle
    </h3>
    """,
    unsafe_allow_html=True
)
st.sidebar.image("pickle_mascot.png", width=150)
st.sidebar.markdown("### Your Study Buddy")
st.sidebar.write("Ribbit! Let's get things done.")

page = st.sidebar.radio(
    "Navigation",
    [
        "🏠 Home",
        "📚 Assignments",
        "⏰ Deadlines",
        "🌿 Study Planner"
    ]
)

st.sidebar.divider()
st.sidebar.success("Remember to take breaks, ribbit! 💚")

# ----------------------------
# HOME DASHBOARD
# ----------------------------


   
if page == "🏠 Home":
    col_pickle, col_welcome = st.columns([1, 4])

    with col_pickle:
        st.image("pickle_face_front.png", width=280)

    with col_welcome:
        st.markdown("""
        <div class="pickle-banner">
            <h1>Welcome back, ribbit!</h1>
            <h3>I'm Pickle, your personal study buddy 💚</h3>
            <p>Let's make studying a little less stressful.</p>
        </div>
        """, unsafe_allow_html=True)


    st.write("")

    total = len(assignments)
    completed = sum(
        1 for a in assignments if a["status"] == "Submitted"
    )
    pending = total - completed

    col1, col2, col3 = st.columns(3)

    col1.metric("📚 Total Tasks", total)
    col2.metric("🌱 In Progress", pending)
    col3.metric("✨ Completed", completed)

    st.write("")

    st.subheader("🌷 Your Study Progress")

    if total > 0:
        progress = completed / total
        st.progress(progress)
        st.write(f"You've completed {int(progress * 100)}% of your tasks!")
    else:
        st.info("Add your first assignment to start your progress!")

    st.write("")
    pickle_image = get_image_base64("pickle_face_home.png")

    st.markdown(f"""
    <div class="pickle-card">
        <div style="display: flex; align-items: center; gap: 15px;">
            <img src="data:image/png;base64,{pickle_image}" width="65">
            <div>
                <h3>Pickle's Daily Reminder</h3>
                <p>One task at a time. You don't have to do everything today.</p>
                <p>You're allowed to rest, too. 💚</p>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("📅 Upcoming Assignments")

    upcoming = sorted(
        [
            a for a in assignments
            if a["status"] != "Submitted"
            and a["due_date"] >= str(date.today())
        ],
        key=lambda a: a["due_date"]
    )

    if upcoming:
        for a in upcoming[:5]:
            due = date.fromisoformat(a["due_date"])
            days = (due - date.today()).days

            st.write(
                f"📌 **{a['name']}** — {a['course']}  \n"
                f"Due: {due.strftime('%d %b %Y')} "
                f"({days} days left)"
            )
    else:
        st.write("No upcoming assignments. Ribbit! 🐸")

# ----------------------------
# ASSIGNMENT MANAGER
# ----------------------------
st.write("DEBUG PAGE VALUE:", page)
if "Assignments" in page:
    st.write("TEST: Assignment page reached!")

    st.title("📚 My Assignments")
    st.write("Let's organise your academic life!")

    with st.form("assignment_form"):

        name = st.text_input("Assignment Name")
        course = st.text_input("Course Name")
        due = st.date_input("Due Date", min_value=date.today())
        task_type = st.selectbox(
            "Submission Type",
            ["Essay", "Presentation", "Research", "Design Project", "Report", "Other"]
        )

        submitted = st.form_submit_button("🌱 Add Assignment")

        if submitted:
            if name.strip() and course.strip():
                assignments.append({
                    "name": name.strip(),
                    "course": course.strip(),
                    "due_date": str(due),
                    "type": task_type,
                    "status": "Not Started"
                })

                save_assignments()
                st.success("Assignment added! Ribbit! 🐸")
                st.rerun()
            else:
                st.error("Please enter an assignment name and course.")

    st.divider()
    st.subheader("Your Tasks")

    if assignments:
        st.write("DEBUG - Loaded assignments:", assignments)

        for i, a in enumerate(assignments):

            with st.container(border=True):

                st.markdown(f"### 📌 {a['name']}")
                st.write(f"🎓 Course: {a['course']}")
                st.write(f"📄 Type: {a['type']}")
                st.write(f"📅 Due: {a['due_date']}")

                status = st.selectbox(
                    "Status",
                    ["Not Started", "In Progress", "Submitted"],
                    index=["Not Started", "In Progress", "Submitted"].index(a["status"]),
                    key=f"status_{i}"
                )

                if status != a["status"]:
                    assignments[i]["status"] = status
                    save_assignments()
                    st.rerun()

                if st.button("🗑️ Delete Assignment", key=f"delete_{i}"):
                    assignments.pop(i)
                    save_assignments()
                    st.rerun()

    else:
        st.info("No assignments yet. Add your first task above!")

# ----------------------------
# DEADLINE COUNTDOWN
# ----------------------------

elif page == "⏰ Deadlines":

    st.title("⏰ Deadline Countdown")
    st.write("Pickle is keeping an eye on your deadlines!")

    upcoming = sorted(
        [
            a for a in assignments
            if a["status"] != "Submitted"
        ],
        key=lambda a: a["due_date"]
    )

    if upcoming:

        for a in upcoming:

            due = date.fromisoformat(a["due_date"])
            days = (due - date.today()).days

            with st.container(border=True):

                st.subheader(f"📚 {a['name']}")
                st.write(f"Course: {a['course']}")

                if days < 0:
                    st.error(f"⚠️ Overdue by {abs(days)} days!")
                elif days == 0:
                    st.warning("🚨 Due TODAY!")
                elif days <= 3:
                    st.warning(f"⏳ Only {days} days left!")
                else:
                    st.success(f"🌱 {days} days remaining")

    else:
        st.success("No pending deadlines! You're all caught up!")

# ----------------------------
# STUDY PLANNER
# ----------------------------

elif page == "🌿 Study Planner":

    st.title("🌿 Study Planner")
    st.write("Let's plan a gentle, productive study session.")

    activity = st.selectbox(
        "What are we working on?",
        ["Assignment Writing", "Research", "Reading", "Design Work", "Revision"]
    )

    duration = st.select_slider(
        "Study Duration",
        options=[15, 25, 30, 45, 60, 90, 120],
        value=45
    )

    st.markdown(f"""
    <div class="pickle-card">
        <h2>🐸 Your Study Session</h2>
        <h3>{activity}</h3>
        <h3>{duration} minutes of focus</h3>
        <p>Then take a little break. You've got this! 💚</p>
    </div>
    """, unsafe_allow_html=True)

    if st.button("🌱 Start My Study Session"):
        st.session_state.study_started = datetime.now().isoformat()
        st.session_state.study_duration = duration
        st.success("Your session is ready! Let's focus, ribbit! 🐸")

    if st.session_state.get("study_started"):
        start = datetime.fromisoformat(st.session_state.study_started)
        elapsed = (datetime.now() - start).total_seconds()
        remaining = max(
            0,
            int(st.session_state.study_duration * 60 - elapsed)
        )

        if remaining > 0:
            st.write(f"⏳ Time remaining: {remaining // 60}m {remaining % 60}s")
            st.caption("Refresh the page to update the countdown.")
        else:
            st.balloons()
            st.success("Study session complete! Time for a break! 🌷")

st.sidebar.caption("Made with love by Pickle 🐸")

