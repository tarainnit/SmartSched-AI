import pandas as pd


def prepare_data(registrations, subjects, rooms, slots):
    """Cleans the four tables and builds the lookups the scheduler uses."""
    registrations = registrations.copy()
    registrations["student_id"] = registrations["student_id"].astype(str).str.strip()
    registrations["subject_id"] = registrations["subject_id"].astype(str).str.strip()
    registrations = registrations.drop_duplicates()

    subjects = subjects.copy()
    subjects["subject_id"] = subjects["subject_id"].astype(str).str.strip()

    rooms = rooms.copy()
    rooms["room_id"] = rooms["room_id"].astype(str).str.strip()
    rooms["capacity"] = rooms["capacity"].astype(int)

    slots = slots.copy()
    slots["slot_id"] = slots["slot_id"].astype(int)

    subject_ids = list(subjects["subject_id"])
    subject_names = dict(zip(subjects["subject_id"], subjects["subject_name"]))

    # which students take each subject
    students_by_subject = {sid: set() for sid in subject_ids}
    for _, row in registrations.iterrows():
        if row["subject_id"] in students_by_subject:
            students_by_subject[row["subject_id"]].add(row["student_id"])

    # enrolment is counted from the registrations, never typed in
    enrolment = {sid: len(students) for sid, students in students_by_subject.items()}

    # which subjects each student takes
    subjects_by_student = {}
    for subject_id, students in students_by_subject.items():
        for student in students:
            subjects_by_student.setdefault(student, set()).add(subject_id)

    room_info = {
        row["room_id"]: {"name": row["room_name"], "capacity": row["capacity"]}
        for _, row in rooms.iterrows()
    }

    # slot_id order is treated as time order
    slots = slots.sort_values("slot_id").reset_index(drop=True)
    slot_ids = list(slots["slot_id"])
    day_order = list(dict.fromkeys(slots["day"]))

    slot_info = {}
    for position, row in slots.iterrows():
        slot_info[row["slot_id"]] = {
            "day": row["day"],
            "session": row["session"],
            "position": position,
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
    """Turns {subject_id: (slot_id, room_id)} into a table for display."""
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
