# SmartSched AI

# SmartSched AI

**AI-Based Examination Timetable Generator Using Steepest-Ascent Hill Climbing**

SmartSched AI is our AI Theory project. It takes student registrations, subjects, rooms and time slots from CSV files and builds an exam timetable. It starts with a valid timetable and then improves it using steepest-ascent hill climbing, a local search algorithm.

This is a working prototype that runs locally on our computers. It is not deployed anywhere, and it is not a real university management system.

Course: B.Tech. CSE-AI (III) '29, Indira Gandhi Delhi Technical University for Women

---

## Team

|Enrollment No. | Member | Role |
|---|---|---|
| 21001172025 | Tripti | Backend and the hill climbing algorithm |
| 17301172025 | Sanya | Streamlit interface |
| 20501172025 | Tanisha | Research, documentation and testing coordination |
| 18501172025 | Shreya Sharma | Presentation, research paper findings |

## Why we made it

Making an exam timetable by hand gets messy quickly. With many subjects, students and rooms it is easy to end up with:

- a student having two exams at the same time
- two exams in the same room at the same time
- a room that is too small for the students registered
- exams bunched together on one day while other days are empty

We wanted to see if a simple search algorithm could handle this automatically, and to show how the algorithm works on a real problem.

## What it does

- Loads the built-in sample dataset, or four CSV files that you upload
- Checks the files for missing columns, empty values, unknown subjects and duplicate IDs
- Counts how many students are registered for each subject
- Builds a starting timetable that has no clashes
- Improves it with steepest-ascent hill climbing
- Shows the final timetable as a grid of days and sessions
- Compares the starting and final timetable
- Lets you download the final timetable as a CSV file

If a valid timetable cannot be made (for example, a subject has more students than the biggest room), the app says so and does not show a timetable.

## Tech used

| Tool | What we used it for |
|---|---|
| Python | Everything in the backend |
| Streamlit | The web interface |
| Pandas | Reading and handling the CSV data |
| unittest | Testing (comes with Python) |

There is no database. All data comes from CSV files.

## Project structure

```
SmartSched AI/
    .streamlit/
        config.toml          colours and font for the interface
    backend/
        data_handler.py      cleans the data, counts enrolment
        conflict_checker.py  checks the hard constraints
        fitness.py           calculates the soft penalty
        scheduler.py         starting timetable + hill climbing
    data/
        registrations.csv    sample data
        subjects.csv
        rooms.csv
        slots.csv
    frontend/
        app.py               the Streamlit interface
    tests/
        test_scheduler.py
    requirements.txt
    README.md
```

The interface never contains the algorithm. `app.py` only calls one function from the backend:

```python
results = generate_timetable(registrations, subjects, rooms, slots)
```

All four inputs are Pandas DataFrames. The function returns a dictionary. On success it has `status`, `initial_timetable`, `final_timetable`, `initial_metrics` and `final_metrics` (and also `moves_made`). On failure it has `status` and a `message`.

## How to run it

These steps are for Windows with PowerShell. You need Python 3 installed.

**1. Open the project folder in a terminal.**

```powershell
cd "path\to\SmartSched AI"
```

**2. Create a virtual environment (first time only).**

```powershell
python -m venv .venv
```

**3. Activate it.**

```powershell
.venv\Scripts\Activate.ps1
```

If PowerShell says scripts are disabled, run this once and try again:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

**4. Install the packages (first time only).**

```powershell
python -m pip install -r requirements.txt
```

**5. Start the app.**

```powershell
python -m streamlit run frontend/app.py
```

It opens in the browser at `http://localhost:8501`. Run this command from the project folder, because the app looks for the `backend` folder from there.

**6. Use it.**

1. Open the **Dataset** page.
2. Choose "Use sample dataset", or choose "Upload CSV files" and add your four files.
3. Check that the checks pass, then click **Generate timetable**.
4. The **Timetable** page shows the result. Use the download button to get the CSV.

### Running the tests

```powershell
python -m unittest discover tests -v
```

The tests check the enrolment counts, each hard constraint, that every subject is scheduled once, that hill climbing never makes the penalty worse, and the failure cases (room too small, not enough slots).

## CSV file formats

All four files need a header row with exactly these column names.

**registrations.csv** has one row for every student and subject pair.

```
student_id,subject_id
S01,DBMS
S01,AI
```

**subjects.csv**

```
subject_id,subject_name
DBMS,Database Management Systems
```

**rooms.csv**

```
room_id,room_name,capacity
R01,Room 101,6
```

**slots.csv** lists the exam slots in time order. The order of `slot_id` is treated as the order in time, so a lower number is an earlier exam.

```
slot_id,day,session
1,Monday,Morning
2,Monday,Afternoon
```

Enrolment is never typed in. It is counted from the registrations.

The sample dataset has 10 students, 5 subjects, 3 rooms and 10 slots. It is made-up data for demonstration and is not real college data.

## Constraints

**Hard constraints** must always be satisfied. A timetable that breaks any of them is never shown as a result.

1. A student cannot have two exams in the same slot.
2. A room cannot hold two exams in the same slot.
3. A room must be big enough for all the students registered for the subject.
4. Every subject is scheduled exactly once.

**Soft preferences** are nice to have. They are scored as a penalty, and a lower penalty is better.

1. Avoid long gaps between a student's exams.
2. Spread exams across the available days.
3. Avoid back-to-back sessions for a student.

## How the algorithm works

A timetable is stored as a dictionary: `{subject_id: (slot_id, room_id)}`.

**Step 1: a valid starting timetable.** The subjects are placed one at a time, biggest first, in a random slot and room that does not break any hard constraint. If a subject cannot be placed, the code goes back and changes an earlier choice (backtracking). If it cannot find a timetable after 50,000 attempts, the app reports a failure.

**Step 2: neighbours.** A neighbour is a timetable that is one small change away. we use two kinds of change:
- move one subject to a slot and room that nobody is using
- swap the slot and room of two subjects

**Step 3: steepest-ascent hill climbing.** On every step the algorithm looks at all neighbours, throws away any that break a hard constraint, and picks the one with the lowest penalty. If that one is better than the current timetable, it moves there and repeats. It stops when no neighbour is better, or after 200 moves.

**The penalty.** The soft penalty is the weighted total of three parts:

| Part | What it counts | Weight |
|---|---|---|
| Gaps | each empty day between a student's exams, beyond one study day | 1 |
| Balance | each exam above an even share for a day | 2 |
| Consecutive | each pair of back-to-back sessions for a student | 3 |

The weights are constants at the top of `backend/fitness.py` and can be changed.

## Results

On the sample dataset with the default random seed (42), the soft penalty went from 14 to 2 in 2 moves, with 0 clashes, 0 room clashes, 0 capacity problems and no missing subjects.

We also tried a larger test set of 240 students (3 branches of 80), 8 subjects, 5 rooms and 12 slots. It also gave a valid timetable. With seed 42 the penalty went from 960 to 720. With two other seeds it ended at 480 and 960.

That last part matters. Different starting timetables ended at different final penalties.

## Limitations

- **Hill climbing can get stuck.** It stops when no single move gives an improvement. That is a local optimum. It may not be the best possible timetable, so we say it improves the timetable and not that it finds the best one.
- **The starting timetable is random.** The "before" in the comparison is the algorithm's own starting point, not a timetable made by a person.
- **It is built for small data.** The algorithm checks every possible move on every step, so datasets with hundreds of subjects would be slow. We only tested the sample data and the larger set described above.
- **Names must match exactly.** `AI` and `ai` count as different subjects.
- **Slot order matters.** The program assumes a smaller `slot_id` is earlier in time.
- **Only a limited set of checks.** The interface checks the basics, but it cannot catch every mistake in an uploaded file.

## Possible improvements

- Run hill climbing from several random starting timetables and keep the best one
- Let the user choose the penalty weights in the interface
- Add holidays, or limits on how many exams a student can have in one day

## References
Muklason, A., Pratama, E. J., & Premananda, I. G. A. (2024). Generic University Examination Timetabling System with Steepest-Ascent Hill Climbing Hyper-heuristic Algorithm. Procedia Computer Science, 234, 584–591. DOI: 10.1016/j.procs.2024.03.043

Ghaffar, A., Din, I. U., Tariq, A., & Zafar, M. H. (2025). Hybridization and artificial intelligence in optimizing university examination timetabling problem: A systematic review. Review of Education, 13(2), e70071. DOI: 10.1002/rev3.70071

Muklason, A., Tendio, Y., Depari, H. A., Nuriman, M. A., & Premananda, I. G. A. (2024). The performance analysis of hyper-heuristics algorithms over examination timetabling problems. IAES International Journal of Artificial Intelligence, 13(2).