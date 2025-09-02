import streamlit as st
import pandas as pd
from datetime import date, datetime

# --- Page Config ---
st.set_page_config(page_title="Advanced To-Do", page_icon="📝", layout="wide")

# --- State ---
if "tasks" not in st.session_state:
    st.session_state.tasks = pd.DataFrame(columns=["Task", "Due Date", "Priority", "Done", "Created"])

# --- UI ---
st.title("📝 To-Do List App")

# --- Add Task ---
with st.form("add_task", clear_on_submit=True):
    col1, col2, col3, col4 = st.columns([3, 2, 2, 1])
    task = col1.text_input("Task", placeholder="Enter a new task...")
    due = col2.date_input("Due Date", value=date.today())
    priority = col3.selectbox("Priority", ["Low", "Normal", "High"])
    submitted = col4.form_submit_button("➕ Add")
    if submitted and task:
        new_row = {
            "Task": task,
            "Due Date": due,
            "Priority": priority,
            "Done": False,
            "Created": datetime.now()
        }
        st.session_state.tasks = pd.concat([st.session_state.tasks, pd.DataFrame([new_row])], ignore_index=True)

# --- Dashboard Metrics ---
df = st.session_state.tasks
if not df.empty:
    total = len(df)
    completed = (df["Done"] == True).sum()
    active = (df["Done"] == False).sum()
    overdue = ((df["Done"] == False) & (df["Due Date"] < date.today())).sum()

    colA, colB, colC, colD = st.columns(4)
    colA.metric("📌 Total Tasks", total)
    colB.metric("✅ Completed", completed)
    colC.metric("🕒 Active", active)
    colD.metric("⚠️ Overdue", overdue)

    st.progress(completed / total if total > 0 else 0)

# --- Controls ---
col1, col2, col3, col4 = st.columns(4)
with col1:
    filter_status = st.selectbox("Filter", ["All", "Active", "Completed", "Overdue"])
with col2:
    sort_by = st.selectbox("Sort By", ["Created", "Due Date", "Priority", "Task"])
with col3:
    search = st.text_input("Search")
with col4:
    st.download_button("📥 Export CSV", df.to_csv(index=False), "tasks.csv", "text/csv")

uploaded = st.file_uploader("📤 Import CSV", type="csv")
if uploaded:
    st.session_state.tasks = pd.read_csv(uploaded, parse_dates=["Created"])

# --- Filter & Sort ---
tasks = df.copy()
if filter_status == "Active":
    tasks = tasks[tasks["Done"] == False]
elif filter_status == "Completed":
    tasks = tasks[tasks["Done"] == True]
elif filter_status == "Overdue":
    tasks = tasks[(tasks["Done"] == False) & (tasks["Due Date"] < date.today())]

if search:
    tasks = tasks[tasks["Task"].str.contains(search, case=False, na=False)]

if sort_by == "Due Date":
    tasks = tasks.sort_values("Due Date")
elif sort_by == "Priority":
    order = {"High": 0, "Normal": 1, "Low": 2}
    tasks = tasks.sort_values("Priority", key=lambda x: x.map(order))
elif sort_by == "Task":
    tasks = tasks.sort_values("Task")
elif sort_by == "Created":
    tasks = tasks.sort_values("Created")

# --- Task List ---
if tasks.empty:
    st.info("No tasks available. Add one above ✨")
else:
    st.subheader("📋 Task List")
    for i, row in tasks.iterrows():
        cols = st.columns([0.07, 3, 1.2, 1.2, 0.5])
        with cols[0]:
            done = st.checkbox("", value=row["Done"], key=f"done_{i}")
            st.session_state.tasks.loc[tasks.index[i], "Done"] = done
        with cols[1]:
            task_str = f"**{row['Task']}**"
            if row["Done"]:
                task_str = f"~~{task_str}~~ ✅"
            elif row["Due Date"] < date.today():
                task_str += " ⚠️"
            st.markdown(task_str)
        with cols[2]:
            st.markdown(f"📅 {row['Due Date']}")
        with cols[3]:
            color = "🔴" if row["Priority"] == "High" else ("🟡" if row["Priority"] == "Normal" else "🟢")
            st.markdown(f"{color} {row['Priority']}")
        with cols[4]:
            if st.button("🗑️", key=f"del_{i}"):
                st.session_state.tasks.drop(tasks.index[i], inplace=True)
                st.session_state.tasks.reset_index(drop=True, inplace=True)
                st.experimental_rerun()

# --- Bulk Actions ---
if not df.empty:
    st.subheader("⚡ Bulk Actions")
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("✅ Mark All Done"):
            st.session_state.tasks["Done"] = True
    with col2:
        if st.button("🔄 Restore All"):
            st.session_state.tasks["Done"] = False
    with col3:
        if st.button("🗑️ Clear Completed"):
            st.session_state.tasks = st.session_state.tasks[st.session_state.tasks["Done"] == False]
            st.session_state.tasks.reset_index(drop=True, inplace=True)