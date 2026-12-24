import html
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
:root {
    --ink: #1F2933;
    --navy: #234E70;
    --wash: #F3F5F7;
    --rule: #D5DAE0;
    --tint: #E6EEF5;
    --muted: #5B6670;
}

[data-testid="stMainBlockContainer"] {
    max-width: 1120px;
    padding: 4.5rem 2rem 3rem 2rem;
}

h1, h2, h3 {
    font-family: Georgia, "Times New Roman", serif !important;
    color: var(--ink);
    letter-spacing: 0 !important;
}
h1 { font-size: 2rem !important; font-weight: 700 !important; }
h2 { font-size: 1.45rem !important; font-weight: 700 !important; }
h3 { font-size: 1.1rem !important; font-weight: 700 !important; }

.sitebar {
    display: flex;
    align-items: baseline;
    gap: 1rem;
    border-bottom: 1px solid var(--rule);
    padding-bottom: 0.7rem;
    margin-bottom: 2rem;
}
.sitebar .name {
    font-family: Georgia, "Times New Roman", serif;
    font-size: 1.35rem;
    font-weight: 700;
    color: var(--navy);
}
.sitebar .tag { font-size: 0.85rem; color: var(--muted); }

.hero-title {
    font-family: Georgia, "Times New Roman", serif;
    font-size: 3rem;
    line-height: 1.08;
    font-weight: 700;
    color: var(--ink);
    margin: 0.2rem 0 1.1rem 0;
}
.hero-lede {
    font-size: 1.1rem;
    line-height: 1.55;
    max-width: 33rem;
    margin: 0 0 0.8rem 0;
}
.hero-note {
    font-size: 0.88rem;
    line-height: 1.5;
    max-width: 33rem;
    color: var(--muted);
    margin: 0 0 1.4rem 0;
}

.tt-wrap { overflow-x: auto; }
table.tt {
    width: 100%;
    min-width: 640px;
    border-collapse: collapse;
    table-layout: fixed;
    margin: 0;
}
table.tt th, table.tt td {
    border: 1px solid var(--rule) !important;
    padding: 0.55rem 0.7rem;
    text-align: left;
    vertical-align: top;
    background: #FFFFFF;
}
table.tt th {
    background: var(--wash);
    font-size: 0.9rem;
    font-weight: 600;
}
table.tt th.rowhead { width: 6.5rem; }
table.tt td { height: 5.4rem; }
table.tt td.filled {
    background: var(--tint);
    border-left: 3px solid var(--navy) !important;
}
table.tt td.none { background: var(--wash); }
.sid { font-weight: 700; font-size: 0.98rem; }
.sname { font-size: 0.82rem; color: var(--muted); line-height: 1.3; }
.smeta { font-size: 0.82rem; margin-top: 0.35rem; }

table.mini { min-width: 0; }
table.mini td {
    height: 2.5rem;
    font-size: 0.8rem;
    color: var(--muted);
    padding: 0.4rem 0.6rem;
}
table.mini th { font-size: 0.82rem; padding: 0.4rem 0.6rem; }

ol.steps { list-style: none; padding: 0 !important; margin: 0 !important; counter-reset: step; }
ol.steps li {
    margin: 0 !important;
    padding-left: 0 !important;
    counter-increment: step;
    display: grid;
    grid-template-columns: 3rem 1fr;
    padding: 0.95rem 0;
    border-top: 1px solid var(--rule);
    max-width: 46rem;
}
ol.steps li:last-child { border-bottom: 1px solid var(--rule); }
ol.steps li::before {
    content: counter(step);
    font-family: Georgia, "Times New Roman", serif;
    font-size: 1.5rem;
    line-height: 1.2;
    color: var(--navy);
}
ol.steps b { display: block; margin-bottom: 0.15rem; }
ol.steps span { color: var(--muted); font-size: 0.95rem; }

table.plain {
    border-collapse: collapse;
    width: 100%;
    max-width: 640px;
}
table.plain th, table.plain td {
    border: none !important;
    border-bottom: 1px solid var(--rule) !important;
    padding: 0.5rem 0.7rem 0.5rem 0;
    text-align: left;
    background: transparent;
}
table.plain th { font-size: 0.88rem; color: var(--muted); font-weight: 600; }
table.plain td.num, table.plain th.num { text-align: right; width: 6rem; }
table.plain tr.gap td { border-bottom: 2px solid var(--ink) !important; }

.section-gap { margin-top: 2.6rem; }
.stButton > button, .stDownloadButton > button { border-radius: 3px; }
footer { visibility: hidden; }
@media (max-width: 640px) {
    [data-testid="stMainBlockContainer"] { padding: 4.5rem 1rem 2rem 1rem; }
    .sitebar { flex-wrap: wrap; gap: 0.2rem 1rem; }
    .sitebar .name { white-space: nowrap; }
    .hero-title { font-size: 2.1rem; }
    .hero-lede { font-size: 1rem; }
    table.mini th, table.mini td {
        padding: 0.3rem 0.25rem;
        font-size: 0.72rem;
        white-space: nowrap;
    }
    table.mini th.rowhead { width: 4.6rem; }
}
</style>
""", unsafe_allow_html=True)


def esc(value):
    return html.escape(str(value))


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
# TIMETABLE GRID (days across, sessions down)
# ==================================================

def slot_layout(slots):
    days = list(dict.fromkeys(slots["day"]))
    sessions = list(dict.fromkeys(slots["session"]))
    valid = set(zip(slots["day"], slots["session"]))
    return days, sessions, valid


def timetable_grid(timetable, slots):
    """HTML grid of the timetable. One cell per slot, empty if nothing is set."""
    days, sessions, valid = slot_layout(slots)

    placed = {}
    for _, row in timetable.iterrows():
        placed.setdefault((row["day"], row["session"]), []).append(row)

    head = "".join(f"<th>{esc(d)}</th>" for d in days)
    body = ""
    for session in sessions:
        body += f'<tr><th class="rowhead">{esc(session)}</th>'
        for day in days:
            if (day, session) not in valid:
                body += '<td class="none"></td>'
            elif (day, session) in placed:
                inner = ""
                for r in placed[(day, session)]:
                    inner += (
                        f'<div class="sid">{esc(r["subject_id"])}</div>'
                        f'<div class="sname">{esc(r["subject_name"])}</div>'
                        f'<div class="smeta">{esc(r["room_name"])}, '
                        f'{esc(r["enrolment"])} students</div>'
                    )
                body += f'<td class="filled">{inner}</td>'
            else:
                body += "<td></td>"
        body += "</tr>"

    return (
        '<div class="tt-wrap"><table class="tt">'
        f'<tr><th class="rowhead"></th>{head}</tr>{body}</table></div>'
    )


def slot_grid(slots):
    """Small grid showing the slot numbers of a dataset (no exams placed)."""
    days, sessions, valid = slot_layout(slots)
    numbers = {(r["day"], r["session"]): r["slot_id"] for _, r in slots.iterrows()}

    head = "".join(f"<th>{esc(d[:3])}</th>" for d in days)
    body = ""
    for session in sessions:
        body += f'<tr><th class="rowhead">{esc(session)}</th>'
        for day in days:
            label = f"Slot {numbers[(day, session)]}" if (day, session) in valid else ""
            body += f"<td>{esc(label)}</td>"
        body += "</tr>"

    return (
        '<div class="tt-wrap"><table class="tt mini">'
        f'<tr><th class="rowhead"></th>{head}</tr>{body}</table></div>'
    )


# ==================================================
# PAGES
# ==================================================

def home_page():
    left, right = st.columns([5, 4], gap="large", vertical_alignment="center")

    with left:
        st.markdown(
            '<div class="hero-title">Exam timetables without clashes</div>'
            '<p class="hero-lede">Give SmartSched the registrations, subjects, '
            "rooms and time slots. It builds a valid timetable first, then "
            "improves it with a local search algorithm.</p>"
            '<p class="hero-note">The algorithm is steepest-ascent hill climbing. '
            "It lowers a penalty score, but it can stop at a local optimum, so "
            "the result is an improvement, not a guaranteed best.</p>",
            unsafe_allow_html=True,
        )
        if st.button("Open the dataset page", type="primary"):
            st.switch_page(dataset_pg)

    with right:
        st.markdown(slot_grid(get_sample_data()[3]), unsafe_allow_html=True)
        st.caption(
            "The ten slots of the sample dataset. Every subject is placed "
            "in one slot and one room."
        )

    st.markdown('<div class="section-gap"></div>', unsafe_allow_html=True)
    st.header("How it works")
    st.markdown(
        '<ol class="steps">'
        "<li><div><b>Add your data</b>"
        "<span>Use the sample dataset, or upload registrations, subjects, "
        "rooms and slots as CSV files.</span></div></li>"
        "<li><div><b>Check it</b>"
        "<span>The dataset page reports missing columns, unknown subjects "
        "and empty values before anything runs.</span></div></li>"
        "<li><div><b>Generate</b>"
        "<span>A valid starting timetable is built, then hill climbing "
        "moves and swaps exams to lower the penalty.</span></div></li>"
        "<li><div><b>Read and download</b>"
        "<span>The result appears as a day-by-session grid, with scores "
        "before and after. Download it as CSV.</span></div></li>"
        "</ol>",
        unsafe_allow_html=True,
    )

    st.markdown('<div class="section-gap"></div>', unsafe_allow_html=True)
    st.header("What a timetable must satisfy")
    must, prefer = st.columns(2, gap="large")
    with must:
        st.subheader("Required")
        st.markdown(
            "- No student has two exams in the same slot.\n"
            "- No room hosts two exams in the same slot.\n"
            "- Every room is large enough for the students registered.\n"
            "- Every subject is scheduled exactly once."
        )
        st.caption("A timetable that breaks any of these is never shown as a result.")
    with prefer:
        st.subheader("Preferred")
        st.markdown(
            "- Few long gaps between a student's exams.\n"
            "- Exams spread across the available days.\n"
            "- No back-to-back sessions for a student."
        )
        st.caption("These are scored as a penalty. Lower is better.")


def dataset_page():
    st.title("Dataset")
    st.write(
        "Choose the data to schedule. The checks below run as soon as "
        "all four tables are loaded."
    )

    source = st.radio(
        "Data source",
        ["Use sample dataset", "Upload CSV files"],
        horizontal=True,
    )

    if source == "Use sample dataset":
        data = get_sample_data()
        st.caption(
            "The sample data is simulated for demonstration. "
            "It is not real college examination data."
        )
    else:
        left, right = st.columns(2)
        with left:
            reg_file = st.file_uploader(
                "registrations.csv (student_id, subject_id)", type=["csv"]
            )
            sub_file = st.file_uploader(
                "subjects.csv (subject_id, subject_name)", type=["csv"]
            )
        with right:
            room_file = st.file_uploader(
                "rooms.csv (room_id, room_name, capacity)", type=["csv"]
            )
            slot_file = st.file_uploader(
                "slots.csv (slot_id, day, session)", type=["csv"]
            )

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
        st.error("Fix these problems in your files:\n\n" + "\n".join(f"- {e}" for e in errors))
        return

    st.success("All four tables passed the basic checks.")

    st.markdown('<div class="section-gap"></div>', unsafe_allow_html=True)
    st.header("What was loaded")
    st.write(
        f"{registrations['student_id'].nunique()} students, "
        f"{len(subjects)} subjects, {len(rooms)} rooms and "
        f"{len(slots)} time slots."
    )

    clicked = st.button("Generate timetable", type="primary")
    st.caption(
        "This builds a valid starting timetable, then improves it. "
        "It takes a moment."
    )

    st.markdown('<div class="section-gap"></div>', unsafe_allow_html=True)
    st.header("Preview")
    tabs = st.tabs(["Registrations", "Subjects", "Rooms", "Time slots"])
    for tab, df in zip(tabs, [registrations, subjects, rooms, slots]):
        with tab:
            st.dataframe(df, hide_index=True, height=260)

    if clicked:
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
        st.session_state["timetable_slots"] = slots

        if results.get("status") == "success":
            st.switch_page(results_pg)
        else:
            st.error(
                results.get("message", "A valid timetable could not be generated.")
            )


METRIC_NAMES = {
    "student_conflicts": "Student clashes",
    "room_conflicts": "Room clashes",
    "capacity_violations": "Room capacity violations",
    "unscheduled_subjects": "Unscheduled subjects",
    "soft_penalty": "Soft penalty",
}
HARD_KEYS = [
    "student_conflicts", "room_conflicts",
    "capacity_violations", "unscheduled_subjects",
]


def metrics_table(initial, final):
    keys = [k for k in METRIC_NAMES if k in initial or k in final]
    keys += [k for k in list(initial) + list(final) if k not in METRIC_NAMES]
    keys = list(dict.fromkeys(keys))

    rows = ""
    for i, key in enumerate(keys):
        name = METRIC_NAMES.get(key, key.replace("_", " ").capitalize())
        last_hard = key == HARD_KEYS[-1]
        css = ' class="gap"' if last_hard else ""
        rows += (
            f"<tr{css}><td>{esc(name)}</td>"
            f'<td class="num">{esc(initial.get(key, "N/A"))}</td>'
            f'<td class="num">{esc(final.get(key, "N/A"))}</td></tr>'
        )
    return (
        '<table class="plain"><tr><th>Measure</th>'
        '<th class="num">Initial</th><th class="num">Final</th></tr>'
        f"{rows}</table>"
    )


def results_page():
    st.title("Timetable")

    results = st.session_state.get("timetable_results")
    slots = st.session_state.get("timetable_slots")
    if results is None or slots is None:
        st.info("No timetable yet. Load a dataset and generate one from the Dataset page.")
        return

    if results.get("status") != "success":
        st.error(results.get("message", "A valid timetable could not be generated."))
        return

    final_timetable = results["final_timetable"]
    initial_timetable = results["initial_timetable"]
    initial_metrics = results.get("initial_metrics", {})
    final_metrics = results.get("final_metrics", {})

    hard_ok = all(final_metrics.get(k, 0) == 0 for k in HARD_KEYS)
    if not hard_ok:
        st.error("This timetable still breaks a required rule, so it is not valid.")
    else:
        sentence = f"{len(final_timetable)} subjects scheduled. All required rules are met."
        before = initial_metrics.get("soft_penalty")
        after = final_metrics.get("soft_penalty")
        moves = results.get("moves_made")
        if before is not None and after is not None:
            sentence += f" The soft penalty went from {before} to {after}"
            sentence += f" in {moves} moves." if moves is not None else "."
        st.markdown(sentence)

    st.markdown(timetable_grid(final_timetable, slots), unsafe_allow_html=True)
    st.write("")
    st.download_button(
        "Download as CSV",
        data=final_timetable.to_csv(index=False).encode("utf-8"),
        file_name="smartsched_timetable.csv",
        mime="text/csv",
    )

    st.markdown('<div class="section-gap"></div>', unsafe_allow_html=True)
    st.header("Before and after")
    st.markdown(metrics_table(initial_metrics, final_metrics), unsafe_allow_html=True)
    st.caption(
        "The first four rows must be 0 for a timetable to count as valid. "
        "The soft penalty is a score for comparing timetables, not a percentage."
    )

    with st.expander("Starting timetable, before improvement"):
        st.markdown(timetable_grid(initial_timetable, slots), unsafe_allow_html=True)
    with st.expander("Final timetable as a table"):
        st.dataframe(final_timetable, hide_index=True)


# ==================================================
# NAVIGATION AND PAGE FRAME
# ==================================================

home_pg = st.Page(home_page, title="Home", default=True)
dataset_pg = st.Page(dataset_page, title="Dataset", url_path="dataset")
results_pg = st.Page(results_page, title="Timetable", url_path="timetable")

current_page = st.navigation([home_pg, dataset_pg, results_pg], position="top")

st.markdown(
    '<div class="sitebar"><span class="name">SmartSched AI</span>'
    '<span class="tag">Examination timetable generator</span></div>',
    unsafe_allow_html=True,
)

current_page.run()

st.caption("SmartSched AI, an academic project prototype.")
