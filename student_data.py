
import json
import os

DATA_FILE = os.path.join(os.path.dirname(__file__), "students.json")

default_students = {
    "237243": {
        "name": "Student One",
        "scores": [
            {"date": "September", "reading": 480, "math": 450, "language": 430},
            {"date": "October", "reading": 515, "math": 510, "language": 460},
            {"date": "November", "reading": 525, "math": 540, "language": 485}
        ]
    },
    "481526": {
        "name": "Student Two",
        "scores": [
            {"date": "September", "reading": 470, "math": 440, "language": 460},
            {"date": "October", "reading": 510, "math": 475, "language": 480},
            {"date": "November", "reading": 540, "math": 520, "language": 495}
        ]
    },
    "629315": {
        "name": "Student Three",
        "scores": [
            {"date": "September", "reading": 550, "math": 500, "language": 490},
            {"date": "October", "reading": 560, "math": 525, "language": 515},
            {"date": "November", "reading": 570, "math": 545, "language": 540}
        ]
    }
}


def save_students(student_records):
    with open(DATA_FILE, "w") as file:
        json.dump(student_records, file, indent=4)


def load_students():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as file:
            return json.load(file)

    save_students(default_students)
    return default_students


def validate_students(student_records):
    if not isinstance(student_records, dict):
        raise ValueError("Student data must be a dictionary.")

    for student_id, student in student_records.items():
        if not student_id or not isinstance(student, dict):
            raise ValueError("Invalid student record.")

        if not student.get("name", "").strip():
            raise ValueError(f"Student {student_id} has no name.")

        if not isinstance(student.get("scores"), list):
            raise ValueError(f"Student {student_id} has invalid scores.")

        for score in student["scores"]:
            for subject in ("reading", "math", "language"):
                value = score.get(subject)
                if not isinstance(value, (int, float)) or not 0 <= value <= 800:
                    raise ValueError(
                        f"Invalid {subject} score for student {student_id}."
                    )

    return True


def search_students(search_term):
    records = load_students()
    search_term = str(search_term).strip().lower()

    return {
        student_id: student
        for student_id, student in records.items()
        if search_term in student_id.lower()
        or search_term in student["name"].lower()
    }


def filter_students(subject, minimum_score):
    records = load_students()

    if subject not in ("reading", "math", "language"):
        raise ValueError("Invalid subject.")

    try:
        minimum_score = float(minimum_score)
    except (TypeError, ValueError):
        raise ValueError("Enter a valid minimum score.")

    return {
        student_id: student
        for student_id, student in records.items()
        if any(
            score[subject] >= minimum_score
            for score in student["scores"]
        )
    }


def get_score_summary():
    records = load_students()
    summary = {}

    for subject in ("reading", "math", "language"):
        scores = [
            score[subject]
            for student in records.values()
            for score in student["scores"]
        ]

        summary[subject] = {
            "average": round(sum(scores) / len(scores), 2) if scores else 0,
            "highest": max(scores) if scores else 0,
            "lowest": min(scores) if scores else 0,
            "total": len(scores)
        }

    return summary


students = load_students()
