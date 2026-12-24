"""
Hard constraint checks.

A timetable is a dictionary: {subject_id: (slot_id, room_id)}.
Every function here returns a count of violations, so 0 means "fine".
"""

from collections import Counter


def student_clashes(timetable, data):
    """H1: a student sitting two exams in the same slot."""
    total = 0
    for student, subject_set in data["subjects_by_student"].items():
        slots_used = Counter(timetable[s][0] for s in subject_set if s in timetable)
        total += sum(n - 1 for n in slots_used.values() if n > 1)
    return total


def room_clashes(timetable, data):
    """H2: the same room used for two exams in the same slot."""
    places = Counter(timetable.values())
    return sum(n - 1 for n in places.values() if n > 1)


def capacity_violations(timetable, data):
    """H3: more students registered than the room can hold."""
    total = 0
    for subject_id, (slot_id, room_id) in timetable.items():
        if data["enrolment"][subject_id] > data["room_info"][room_id]["capacity"]:
            total += 1
    return total


def unscheduled_subjects(timetable, data):
    """H4: subjects missing from the timetable.

    A dictionary can only hold a subject once, so "scheduled twice"
    cannot happen in this representation.
    """
    return sum(1 for s in data["subject_ids"] if s not in timetable)


def count_violations(timetable, data):
    return {
        "student_conflicts": student_clashes(timetable, data),
        "room_conflicts": room_clashes(timetable, data),
        "capacity_violations": capacity_violations(timetable, data),
        "unscheduled_subjects": unscheduled_subjects(timetable, data),
    }


def is_valid(violations):
    return all(count == 0 for count in violations.values())
