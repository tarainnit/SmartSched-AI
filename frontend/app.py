import sys
from pathlib import Path

import pandas as pd
import streamlit as st

# Lets Python find the backend/ folder when the app is started with
# "python -m streamlit run frontend/app.py" from the project root.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

st.set_page_config(page_title="SmartSched AI", layout="wide")

st.markdown("""
<style>
[data-testid="stMainBlockContainer"] {
    max-width: 1100px;
    padding: 2rem 2rem 3rem 2rem;
}
h1 { font-size: 1.7rem !important; font-weight: 700 !important; color: #234E70; }
h2, h3 { font-size: 1.15rem !important; font-weight: 700 !important; }
.site-title {
    border-bottom: 2px solid #234E70;
    padding-bottom: 0.6rem;
    margin-bottom: 1.5rem;
}
.site-title .name { font-size: 1.5rem; font-weight: 700; color: #234E70; }
.site-title .sub { font-size: 0.9rem; color: #5B6670; }
.stButton > button, .stDownloadButton > button { border-radius: 3px; }
footer { visibility: hidden; }
</style>
""", unsafe_allow_html=True)


# ==================================================
# SAMPLE DATA AND VALIDATION
# ==================================================

def get_sample_data():
    registrations = pd.DataFrame([
        ["S01", "DBMS"], ["S01", "AI"],
        ["S02", "DBMS"], ["S02", "MATH"],
        ["S03", "AI"], ["S03", "OS"], ["S03", "CN"],
        ["S04", "MATH"], ["S04", "CN"],
        ["S05", "DBMS"], ["S05", "CN"],
        ["S06", "AI"], ["S06", "MATH"],
        ["S07", "OS"], ["S07", "DBMS"],
        ["S08", "CN"], ["S08", "AI"],
        ["S09", "OS"], ["S09", "MATH"],
        ["S10", "DBMS"], ["S10", "AI"], ["S10", "CN"],
    ], columns=["student_id", "subject_id"])

    subjects = pd.DataFrame([
        ["DBMS", "Database Management Systems"],
        ["AI", "Artificial Intelligence"],
        ["MATH", "Mathematics"],
        ["OS", "Operating Systems"],
        ["CN", "Computer Networks"],
    ], columns=["subject_id", "subject_name"])

    rooms = pd.DataFrame([
        ["R01", "Room 101", 6],
        ["R02", "Room 102", 5],
        ["R03", "Room 103", 4],
    ], columns=["room_id", "room_name", "capacity"])

    slots = pd.DataFrame([
        [1, "Monday", "Morning"], [2, "Monday", "Afternoon"],
        [3, "Tuesday", "Morning"], [4, "Tuesday", "Afternoon"],
        [5, "Wednesday", "Morning"], [6, "Wednesday", "Afternoon"],
        [7, "Thursday", "Morning"], [8, "Thursday", "Afternoon"],
        [9, "Friday", "Morning"], [10, "Friday", "Afternoon"],
    ], columns=["slot_id", "day", "session"])

    return registrations, subjects, rooms, slots


def validate_data(registrations, subjects, rooms, slots):
    """Returns a list of error messages. An empty list means the data is fine."""
    errors = []

    tables = {
        "Registrations": (registrations, ["student_id", "subject_id"]),
        "Subjects": (subjects, ["subject_id", "subject_name"]),
        "Rooms": (rooms, ["room_id", "room_name", "capacity"]),
        "Slots": (slots, ["slot_id", "day", "session"]),
    }

    for name, (df, columns) in tables.items():
        missing = [c for c in columns if c not in df.columns]
        if missing:
            errors.append(f"{name}: missing columns: {', '.join(missing)}")
    if errors:
        return errors

    for name, (df, _) in tables.items():
        if df.empty:
            errors.append(f"{name} file is empty.")
        elif df.isnull().any().any():
            errors.append(f"{name} contains empty values.")
    if errors:
        return errors

    unknown = set(registrations["subject_id"].astype(str)) - set(
        subjects["subject_id"].astype(str)
    )
    if unknown:
        errors.append(
            "Unknown subject IDs in registrations: " + ", ".join(sorted(unknown))
        )

    if subjects["subject_id"].duplicated().any():
        errors.append("Duplicate subject IDs found.")
    if rooms["room_id"].duplicated().any():
        errors.append("Duplicate room IDs found.")
    if slots["slot_id"].duplicated().any():
        errors.append("Duplicate slot IDs found.")

    try:
        if (pd.to_numeric(rooms["capacity"]) <= 0).any():
            errors.append("Room capacities must be greater than zero.")
    except (ValueError, TypeError):
        errors.append("Room capacities must contain valid numbers.")

    return errors


# ==================================================
# PAGES
# ==================================================

def home_page():
    st.title("Examination Timetable Generator")
    st.write(
        "SmartSched AI is a prototype that builds an examination timetable "
        "from student registrations, subjects, rooms and available time slots. "
        "It uses Steepest-Ascent Hill Climbing, a local search algorithm, "
        "to improve the timetable."
    )
    st.write(
        "The algorithm improves the timetable according to a penalty score. "
        "It does not guarantee the best possible timetable."
    )

    st.subheader("How to use")
    st.markdown(
        "1. Open the **Dataset** page.\n"
        "2. Use the sample dataset or upload your own four CSV files.\n"
        "3. Check the preview and the validation result.\n"
        "4. Click **Generate timetable**.\n"
        "5. View and download the result on the **Timetable** page."
    )

    st.subheader("Scheduling rules")
    left, right = st.columns(2)
    with left:
        st.markdown(
            "**Must be satisfied**\n"
            "- A student has no two exams in the same slot.\n"
            "- A room hosts only one exam per slot.\n"
            "- The room is large enough for the registered students.\n"
            "- Every subject is scheduled exactly once."
        )
    with right:
        st.markdown(
            "**Preferred where possible**\n"
            "- Fewer gaps between a student's exams.\n"
            "- Exams spread across the available days.\n"
            "- No back-to-back sessions for a student."
        )


def dataset_page():
    st.title("Dataset")

    source = st.radio(
        "Data source",
        ["Use sample dataset", "Upload CSV files"],
        horizontal=True,
    )

    if source == "Use sample dataset":
        data = get_sample_data()
        st.caption(
            "Sample data is simulated for demonstration. "
            "It is not real college examination data."
        )
    else:
        left, right = st.columns(2)
        with left:
            reg_file = st.file_uploader("registrations.csv", type=["csv"])
            sub_file = st.file_uploader("subjects.csv", type=["csv"])
        with right:
            room_file = st.file_uploader("rooms.csv", type=["csv"])
            slot_file = st.file_uploader("slots.csv", type=["csv"])

        files = [reg_file, sub_file, room_file, slot_file]
        if not all(files):
            st.info("Upload all four CSV files to continue.")
            return
        try:
            data = tuple(pd.read_csv(f) for f in files)
        except Exception as error:
            st.error(f"Unable to read the uploaded files: {error}")
            return

    registrations, subjects, rooms, slots = data

    errors = validate_data(registrations, subjects, rooms, slots)
    if errors:
        st.error("The dataset has problems:\n\n" + "\n".join(f"- {e}" for e in errors))
        return

    st.success("Dataset passed the basic checks.")

    st.subheader("Summary")
    summary = pd.DataFrame({
        "Item": ["Students", "Subjects", "Rooms", "Time slots"],
        "Count": [
            registrations["student_id"].nunique(),
            len(subjects),
            len(rooms),
            len(slots),
        ],
    })
    st.table(summary.set_index("Item"))

    st.subheader("Preview")
    tabs = st.tabs(["Registrations", "Subjects", "Rooms", "Time slots"])
    for tab, df in zip(tabs, [registrations, subjects, rooms, slots]):
        with tab:
            st.dataframe(df, hide_index=True)

    st.divider()

    if st.button("Generate timetable", type="primary"):
        try:
            from backend.scheduler import generate_timetable
        except ImportError as error:
            st.error(
                "Could not load generate_timetable() from backend/scheduler.py. "
                "The backend may not be written yet."
            )
            st.caption(str(error))
            return

        with st.spinner("Generating timetable..."):
            try:
                results = generate_timetable(registrations, subjects, rooms, slots)
            except Exception as error:
                st.error(f"An error occurred while generating: {error}")
                return

        st.session_state["timetable_results"] = results

        if results.get("status") == "success":
            st.switch_page(results_pg)
        else:
            st.error(
                results.get("message", "A valid timetable could not be generated.")
            )


def results_page():
    st.title("Timetable")

    results = st.session_state.get("timetable_results")
    if results is None:
        st.info("No timetable yet. Generate one from the Dataset page.")
        return

    if results.get("status") != "success":
        st.error(results.get("message", "A valid timetable could not be generated."))
        return

    final_timetable = results.get("final_timetable")
    initial_timetable = results.get("initial_timetable")

    st.subheader("Final timetable")
    if final_timetable is not None:
        st.dataframe(final_timetable, hide_index=True)
        st.download_button(
            "Download as CSV",
            data=final_timetable.to_csv(index=False).encode("utf-8"),
            file_name="smartsched_timetable.csv",
            mime="text/csv",
        )

    st.subheader("Evaluation")
    initial_metrics = results.get("initial_metrics", {})
    final_metrics = results.get("final_metrics", {})
    if initial_metrics or final_metrics:
        names = list(dict.fromkeys(list(initial_metrics) + list(final_metrics)))
        comparison = pd.DataFrame({
            "Metric": [n.replace("_", " ").capitalize() for n in names],
            "Initial": [initial_metrics.get(n, "N/A") for n in names],
            "Final": [final_metrics.get(n, "N/A") for n in names],
        })
        st.table(comparison.set_index("Metric"))
    else:
        st.info("No evaluation metrics were returned by the backend.")

    if initial_timetable is not None:
        with st.expander("Initial timetable (before improvement)"):
            st.dataframe(initial_timetable, hide_index=True)


# ==================================================
# NAVIGATION AND PAGE FRAME
# ==================================================

home_pg = st.Page(home_page, title="Home", default=True)
dataset_pg = st.Page(dataset_page, title="Dataset")
results_pg = st.Page(results_page, title="Timetable")

current_page = st.navigation([home_pg, dataset_pg, results_pg], position="top")

st.markdown(
    '<div class="site-title">'
    '<div class="name">SmartSched AI</div>'
    '<div class="sub">AI-based examination timetable generator '
    "using Steepest-Ascent Hill Climbing</div>"
    "</div>",
    unsafe_allow_html=True,
)

current_page.run()

st.caption("SmartSched AI | Academic project prototype")