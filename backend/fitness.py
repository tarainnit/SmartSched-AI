"""
Soft preferences.

soft_penalty() gives a number; lower is better. It is only used to
compare timetables that already satisfy every hard constraint.
"""

import math

GAP_WEIGHT = 1
BALANCE_WEIGHT = 2
CONSECUTIVE_WEIGHT = 3

# Empty days between two exams of one student that we still treat as normal
# (one day to study).
FREE_DAYS = 1


def _student_exams(timetable, data):
    """For each student, their exams as (position, day_number), in time order."""
    result = {}
    for student, subject_set in data["subjects_by_student"].items():
        exams = []
        for subject_id in subject_set:
            if subject_id in timetable:
                slot = data["slot_info"][timetable[subject_id][0]]
                exams.append((slot["position"], slot["day_number"]))
        result[student] = sorted(exams)
    return result


def gap_penalty(timetable, data):
    """S1: long stretches of empty days between a student's exams."""
    total = 0
    for exams in _student_exams(timetable, data).values():
        for (_, day_a), (_, day_b) in zip(exams, exams[1:]):
            empty_days = day_b - day_a - 1
            total += max(0, empty_days - FREE_DAYS)
    return total


def consecutive_penalty(timetable, data):
    """S3: a student has exams in two back-to-back sessions."""
    total = 0
    for exams in _student_exams(timetable, data).values():
        for (pos_a, _), (pos_b, _) in zip(exams, exams[1:]):
            if pos_b - pos_a == 1:
                total += 1
    return total


def balance_penalty(timetable, data):
    """S2: too many exams on one day."""
    days = {info["day_number"] for info in data["slot_info"].values()}
    allowed_per_day = math.ceil(len(timetable) / len(days))

    per_day = {}
    for slot_id, room_id in timetable.values():
        day = data["slot_info"][slot_id]["day_number"]
        per_day[day] = per_day.get(day, 0) + 1

    return sum(max(0, count - allowed_per_day) for count in per_day.values())


def soft_penalty(timetable, data):
    return (
        GAP_WEIGHT * gap_penalty(timetable, data)
        + BALANCE_WEIGHT * balance_penalty(timetable, data)
        + CONSECUTIVE_WEIGHT * consecutive_penalty(timetable, data)
    )
