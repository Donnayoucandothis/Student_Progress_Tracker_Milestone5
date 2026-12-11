
import csv
import os

DATA_FILE = os.path.join(os.path.dirname(__file__), "students.csv")


def load_instructor_students():
    students = []

    if not os.path.exists(DATA_FILE):
        raise FileNotFoundError("The students.csv file was not found.")

    with open(DATA_FILE, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        required_columns = {"id", "name", "score", "study_hours"}

        if not required_columns.issubset(reader.fieldnames or []):
            raise ValueError("CSV file is missing required columns.")

        seen_ids = set()

        for row in reader:
            student_id = row["id"].strip()
            name = row["name"].strip()

            if not student_id or not name or student_id in seen_ids:
                continue

            try:
                score = float(row["score"])
                study_hours = float(row["study_hours"])
            except (ValueError, TypeError):
                continue

            if not 0 <= score <= 100 or study_hours < 0:
                continue

            seen_ids.add(student_id)

            students.append({
                "id": student_id,
                "name": name,
                "score": score,
                "study_hours": study_hours
            })

    return students


def search_instructor_students(search_term):
    students = load_instructor_students()
    search_term = search_term.strip().lower()

    return [
        student for student in students
        if search_term in student["name"].lower()
        or search_term in student["id"]
    ]


def filter_instructor_students(minimum_score):
    students = load_instructor_students()
    minimum_score = float(minimum_score)

    return [
        student for student in students
        if student["score"] >= minimum_score
    ]


def get_instructor_summary():
    students = load_instructor_students()

    if not students:
        return {
            "total": 0,
            "average": 0,
            "highest": 0,
            "lowest": 0,
            "average_study_hours": 0
        }

    scores = [student["score"] for student in students]
    hours = [student["study_hours"] for student in students]

    return {
        "total": len(students),
        "average": round(sum(scores) / len(scores), 2),
        "highest": max(scores),
        "lowest": min(scores),
        "average_study_hours": round(sum(hours) / len(hours), 2)
    }
