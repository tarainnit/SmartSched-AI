import sys
import unittest
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from backend.conflict_checker import count_violations, is_valid
from backend.data_handler import prepare_data
from backend.scheduler import generate_timetable


def load_sample():
    names = ["registrations", "subjects", "rooms", "slots"]
    return [pd.read_csv(ROOT / "data" / f"{n}.csv") for n in names]


class TestSampleData(unittest.TestCase):

    def test_enrolment_is_calculated_from_registrations(self):
        data = prepare_data(*load_sample())
        self.assertEqual(
            data["enrolment"],
            {"DBMS": 5, "AI": 5, "MATH": 4, "OS": 3, "CN": 5},
        )

    def test_sample_timetable_is_valid(self):
        results = generate_timetable(*load_sample())
        self.assertEqual(results["status"], "success")

        for key in ["initial_metrics", "final_metrics"]:
            for name, value in results[key].items():
                if name != "soft_penalty":
                    self.assertEqual(value, 0, f"{key}: {name}")

    def test_every_subject_scheduled_once(self):
        results = generate_timetable(*load_sample())
        ids = list(results["final_timetable"]["subject_id"])
        self.assertEqual(sorted(ids), sorted(["DBMS", "AI", "MATH", "OS", "CN"]))

    def test_hill_climbing_never_makes_things_worse(self):
        for seed in range(10):
            results = generate_timetable(*load_sample(), seed=seed)
            before = results["initial_metrics"]["soft_penalty"]
            after = results["final_metrics"]["soft_penalty"]
            self.assertLessEqual(after, before)

    def test_same_seed_gives_same_result(self):
        a = generate_timetable(*load_sample(), seed=7)
        b = generate_timetable(*load_sample(), seed=7)
        self.assertTrue(a["final_timetable"].equals(b["final_timetable"]))


class TestConflictChecker(unittest.TestCase):

    def setUp(self):
        self.data = prepare_data(*load_sample())

    def test_detects_student_clash(self):
        # DBMS and AI share students S01 and S10, so slot 1 for both clashes.
        timetable = {"DBMS": (1, "R01"), "AI": (1, "R02")}
        result = count_violations(timetable, self.data)
        self.assertGreater(result["student_conflicts"], 0)

    def test_detects_room_clash(self):
        timetable = {"DBMS": (1, "R01"), "OS": (1, "R01")}
        result = count_violations(timetable, self.data)
        self.assertEqual(result["room_conflicts"], 1)

    def test_detects_capacity_violation(self):
        # DBMS has 5 students, room R03 holds 4.
        timetable = {"DBMS": (1, "R03")}
        result = count_violations(timetable, self.data)
        self.assertEqual(result["capacity_violations"], 1)

    def test_detects_missing_subjects(self):
        result = count_violations({"DBMS": (1, "R01")}, self.data)
        self.assertEqual(result["unscheduled_subjects"], 4)
        self.assertFalse(is_valid(result))


class TestFailureCases(unittest.TestCase):

    def test_room_too_small(self):
        registrations, subjects, rooms, slots = load_sample()
        rooms["capacity"] = 2
        results = generate_timetable(registrations, subjects, rooms, slots)
        self.assertEqual(results["status"], "failure")

    def test_not_enough_slots(self):
        registrations, subjects, rooms, slots = load_sample()
        slots = slots.head(2)
        results = generate_timetable(registrations, subjects, rooms, slots)
        self.assertEqual(results["status"], "failure")


if __name__ == "__main__":
    unittest.main()
