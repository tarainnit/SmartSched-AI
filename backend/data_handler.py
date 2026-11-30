"""
data_handler.py

Prepares the four input DataFrames for the scheduler and converts a
finished timetable back into a DataFrame for display.
"""

import pandas as pd


def prepare_data(registrations, subjects, rooms, slots):
    """
    Cleans the four DataFrames and builds simple lookup structures.
    Returns one dictionary called 'data' that every other backend
    module receives.
    """

    # --- Clean the text columns (remove stray spaces) ---
    registrations = registrations.copy()
    registrations["student_id"] = registrations["student_id"].astype(str).str.strip()
    registrations["subject_id"] = registrations["subject_id"].astype(str).str.strip()

    # If the same student-subject pair appears twice, count it once.
    registrations = registrations.drop_duplicates()

    subjects = subjects.copy()
    subjects["subject_id"] = subjects["subject_id"].astype(str).str.strip()

    rooms = rooms.copy()
    rooms["room_id"] = rooms["room_id"].astype(str).str.strip()
    rooms["capacity"] = rooms["capacity"].astype(int)

    slots = slots.copy()
    slots["slot_id"] = slots["slot_id"].astype(int)

    # --- Subjects ---
    subject_ids = list(subjects["subject_id"])
    subject_names = dict(zip(subjects["subject_id"], subjects["subject_name"]))

    # --- Which students take which subject ---
    # Example: students_by_subject["AI"] = {"S01", "S03", ...}
    students_by_subject = {sid: set() for sid in subject_ids}
    for _, row in registrations.iterrows():
        if row["subject_id"] in students_by_subject:
            students_by_subject[row["subject_id"]].add(row["student_id"])

    # --- Enrolment is calculated, never typed in by hand ---
    enrolment = {sid: len(students) for sid, students in students_by_subject.items()}

    # --- Which subjects each student takes ---
    # Example: subjects_by_student["S01"] = {"DBMS", "AI"}
    subjects_by_student = {}
    for subject_id, students in students_by_subject.items():
        for student in students:
            subjects_by_student.setdefault(student, set()).add(subject_id)

    # --- Rooms ---
    room_info = {
        row["room_id"]: {"name": row["room_name"], "capacity": row["capacity"]}
        for _, row in rooms.iterrows()
    }

    # --- Slots, in chronological order ---
    # We treat the order of slot_id as the order in time.
    slots = slots.sort_values("slot_id").reset_index(drop=True)
    slot_ids = list(slots["slot_id"])

    day_order = list(dict.fromkeys(slots["day"]))   # days in order of appearance

    slot_info = {}
    for position, row in slots.iterrows():
        slot_info[row["slot_id"]] = {
            "day": row["day"],
            "session": row["session"],
            "position": position,                    # 0, 1, 2, ... in time order
            "day_number": day_order.index(row["day"]),
        }

    return {
        "subject_ids": subject_ids,
        "subject_names": subject_names,
        "students_by_subject": students_by_subject,
        "subjects_by_student": subjects_by_student,
        "enrolment": enrolment,
        "room_info": room_info,
        "slot_ids": slot_ids,
        "slot_info": slot_info,
    }


def timetable_to_dataframe(timetable, data):
    """
    Converts {subject_id: (slot_id, room_id)} into a DataFrame
    with the columns agreed with the frontend.
    Subjects that are not scheduled are left out of the table.
    """
    rows = []
    for subject_id, (slot_id, room_id) in timetable.items():
        slot = data["slot_info"][slot_id]
        room = data["room_info"][room_id]
        rows.append({
            "subject_id": subject_id,
            "subject_name": data["subject_names"][subject_id],
            "enrolment": data["enrolment"][subject_id],
            "day": slot["day"],
            "session": slot["session"],
            "room_id": room_id,
            "room_name": room["name"],
            "_position": slot["position"],
        })

    columns = ["subject_id", "subject_name", "enrolment",
               "day", "session", "room_id", "room_name"]

    if not rows:
        return pd.DataFrame(columns=columns)

    df = pd.DataFrame(rows).sort_values("_position")
    return df[columns].reset_index(drop=True)