"""
Builds a timetable and improves it with steepest-ascent hill climbing.

A timetable is a dictionary: {subject_id: (slot_id, room_id)}.
"""

import random
from itertools import combinations

from backend.conflict_checker import count_violations, is_valid
from backend.data_handler import prepare_data, timetable_to_dataframe
from backend.fitness import soft_penalty

MAX_ITERATIONS = 200
SEARCH_LIMIT = 50000   # stops the initial search if it runs for too long


# --------------------------------------------------
# Step 1: a valid starting timetable
# --------------------------------------------------

def build_initial_timetable(data, rng):
    """
    Places subjects one by one. If a subject cannot be placed, it goes
    back and changes an earlier choice (backtracking). Returns None if
    no valid timetable is found.
    """
    order = list(data["subject_ids"])
    rng.shuffle(order)
    order.sort(key=lambda s: -data["enrolment"][s])   # biggest subjects first

    options = [(slot, room) for slot in data["slot_ids"] for room in data["room_info"]]

    timetable = {}
    students_in_slot = {slot: set() for slot in data["slot_ids"]}
    used_places = set()
    tries = [0]

    def place(i):
        if i == len(order):
            return True
        tries[0] += 1
        if tries[0] > SEARCH_LIMIT:
            return False

        subject = order[i]
        students = data["students_by_subject"][subject]
        choices = options[:]
        rng.shuffle(choices)

        for slot, room in choices:
            if (slot, room) in used_places:
                continue
            if data["enrolment"][subject] > data["room_info"][room]["capacity"]:
                continue
            if students & students_in_slot[slot]:
                continue

            timetable[subject] = (slot, room)
            students_in_slot[slot] |= students
            used_places.add((slot, room))

            if place(i + 1):
                return True

            del timetable[subject]
            students_in_slot[slot] -= students
            used_places.discard((slot, room))

        return False

    if place(0):
        return dict(timetable)
    return None


# --------------------------------------------------
# Step 2: neighbours
# --------------------------------------------------

def get_neighbours(timetable, data):
    """
    Every timetable that differs by one small change:
      - move one subject to a (slot, room) nobody is using
      - swap the (slot, room) of two subjects
    """
    taken = set(timetable.values())
    free_places = [
        (slot, room)
        for slot in data["slot_ids"]
        for room in data["room_info"]
        if (slot, room) not in taken
    ]

    for subject in timetable:
        for place in free_places:
            neighbour = dict(timetable)
            neighbour[subject] = place
            yield neighbour

    for a, b in combinations(timetable, 2):
        neighbour = dict(timetable)
        neighbour[a], neighbour[b] = timetable[b], timetable[a]
        yield neighbour


# --------------------------------------------------
# Step 3: steepest-ascent hill climbing
# --------------------------------------------------

def hill_climb(start, data):
    """
    Looks at all valid neighbours, takes the one with the lowest penalty,
    and repeats. Stops when no neighbour is better (a local optimum)
    or after MAX_ITERATIONS moves.
    """
    current = start
    current_penalty = soft_penalty(current, data)
    moves = 0

    while moves < MAX_ITERATIONS:
        best = None
        best_penalty = current_penalty

        for neighbour in get_neighbours(current, data):
            if not is_valid(count_violations(neighbour, data)):
                continue
            penalty = soft_penalty(neighbour, data)
            if penalty < best_penalty:
                best = neighbour
                best_penalty = penalty

        if best is None:
            break

        current = best
        current_penalty = best_penalty
        moves += 1

    return current, moves


# --------------------------------------------------
# Called by the frontend
# --------------------------------------------------

def get_metrics(timetable, data):
    metrics = count_violations(timetable, data)
    metrics["soft_penalty"] = soft_penalty(timetable, data)
    return metrics


def generate_timetable(registrations, subjects, rooms, slots, seed=42):
    try:
        data = prepare_data(registrations, subjects, rooms, slots)
    except Exception as error:
        return {"status": "failure", "message": f"The data could not be read: {error}"}

    biggest_room = max(info["capacity"] for info in data["room_info"].values())
    for subject_id, count in data["enrolment"].items():
        if count > biggest_room:
            return {
                "status": "failure",
                "message": (
                    f"{subject_id} has {count} students but the largest room "
                    f"holds only {biggest_room}."
                ),
            }

    rng = random.Random(seed)
    initial = build_initial_timetable(data, rng)
    if initial is None:
        return {
            "status": "failure",
            "message": (
                "A valid timetable could not be generated. There may not be "
                "enough time slots or rooms to avoid all clashes."
            ),
        }

    final, moves = hill_climb(initial, data)

    if not is_valid(count_violations(final, data)):
        return {
            "status": "failure",
            "message": "The final timetable still has hard constraint violations.",
        }

    return {
        "status": "success",
        "initial_timetable": timetable_to_dataframe(initial, data),
        "final_timetable": timetable_to_dataframe(final, data),
        "initial_metrics": get_metrics(initial, data),
        "final_metrics": get_metrics(final, data),
        "moves_made": moves,
    }
