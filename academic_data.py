
import csv
import os


DATA_FILE = os.path.join(
    os.path.dirname(__file__),
    "Student_Performance_Dataset.csv"
)

REQUIRED_COLUMNS = [
    "Student_ID",
    "Program",
    "Academic_Year",
    "Study_Hours_Per_Week",
    "Attendance_Percent",
    "Assignment_Score",
    "Midterm_Score",
    "Final_Exam_Score",
    "Overall_Score",
    "Grade"
]

VALID_PROGRAMS = [
    "Computer Science",
    "Information Technology",
    "Cybersecurity",
    "Data Science"
]

PASSING_SCORE = 60


class AcademicDataset:
    """Loads and processes the academic performance dataset."""

    def __init__(self, file_path=DATA_FILE):
        self.file_path = file_path
        self.students = []
        self.skipped_rows = 0
        self.duplicate_rows = 0

    def load_data(self):
        """Load valid student records from the CSV file."""

        if not os.path.exists(self.file_path):
            raise FileNotFoundError(
                "Student_Performance_Dataset.csv was not found."
            )

        students = []
        seen_ids = set()
        self.skipped_rows = 0
        self.duplicate_rows = 0

        with open(
            self.file_path, "r", newline="", encoding="utf-8-sig"
        ) as file:
            reader = csv.DictReader(file)

            if not reader.fieldnames:
                raise ValueError("The dataset is empty.")

            missing_columns = [
                column for column in REQUIRED_COLUMNS
                if column not in reader.fieldnames
            ]

            if missing_columns:
                raise ValueError(
                    "Missing required columns: "
                    + ", ".join(missing_columns)
                )

            for row in reader:
                try:
                    student = self._validate_row(row)

                    student_id = student["Student_ID"]

                    if student_id in seen_ids:
                        self.duplicate_rows += 1
                        continue

                    seen_ids.add(student_id)
                    students.append(student)

                except (ValueError, TypeError, KeyError):
                    self.skipped_rows += 1

        if not students:
            raise ValueError(
                "No valid student records were found in the dataset."
            )

        self.students = students
        return self.students

    def _validate_row(self, row):
        """Check and convert one CSV record."""

        student_id = row["Student_ID"].strip()
        program = row["Program"].strip()
        grade = row["Grade"].strip().upper()

        if not student_id:
            raise ValueError("Missing student ID.")

        if program not in VALID_PROGRAMS:
            raise ValueError("Invalid program.")

        if grade not in ("A", "B", "C", "D", "F"):
            raise ValueError("Invalid grade.")

        student = {
            "Student_ID": student_id,
            "Program": program,
            "Academic_Year": int(row["Academic_Year"]),
            "Study_Hours_Per_Week": int(
                row["Study_Hours_Per_Week"]
            ),
            "Attendance_Percent": int(
                row["Attendance_Percent"]
            ),
            "Assignment_Score": int(row["Assignment_Score"]),
            "Midterm_Score": int(row["Midterm_Score"]),
            "Final_Exam_Score": int(row["Final_Exam_Score"]),
            "Overall_Score": float(row["Overall_Score"]),
            "Grade": grade
        }

        if not 1 <= student["Academic_Year"] <= 4:
            raise ValueError("Invalid academic year.")

        if student["Study_Hours_Per_Week"] < 0:
            raise ValueError("Invalid study hours.")

        if not 0 <= student["Attendance_Percent"] <= 100:
            raise ValueError("Invalid attendance.")

        for field in (
            "Assignment_Score",
            "Midterm_Score",
            "Final_Exam_Score"
        ):
            if not 0 <= student[field] <= 100:
                raise ValueError("Invalid exam or assignment score.")

        if not 0 <= student["Overall_Score"] <= 100:
            raise ValueError("Invalid overall score.")

        return student

    def search_students(self, student_id):
        """Search using a student ID."""

        student_id = student_id.strip().upper()

        return [
            student for student in self.students
            if student["Student_ID"].upper() == student_id
        ]

    def filter_students(self, program=None, academic_year=None,
                        grade=None):
        """Filter records by program, academic year, or grade."""

        results = self.students

        if program:
            results = [
                student for student in results
                if student["Program"] == program
            ]

        if academic_year:
            year = int(academic_year)
            if year not in (1, 2, 3, 4):
                raise ValueError("Academic year must be 1 through 4.")

            results = [
                student for student in results
                if student["Academic_Year"] == year
            ]

        if grade:
            grade = grade.upper()
            if grade not in ("A", "B", "C", "D", "F"):
                raise ValueError("Invalid grade.")

            results = [
                student for student in results
                if student["Grade"] == grade
            ]

        return results

    def sort_students(self, records, sort_by, order="ascending"):
        """Sort records using an approved numeric field."""

        allowed_fields = [
            "Overall_Score",
            "Attendance_Percent",
            "Study_Hours_Per_Week"
        ]

        if sort_by not in allowed_fields:
            raise ValueError("Invalid sort selection.")

        if order not in ("ascending", "descending"):
            raise ValueError("Invalid sort order.")

        return sorted(
            records,
            key=lambda student: student[sort_by],
            reverse=(order == "descending")
        )

    def get_summary(self, records=None):
        """Calculate statistical summaries."""

        records = self.students if records is None else records

        if not records:
            return {
                "total": 0,
                "average_score": 0,
                "average_attendance": 0,
                "highest_score": 0,
                "lowest_score": 0,
                "average_study_hours": 0,
                "average_by_program": {},
                "grade_counts": {},
                "pass_percentage": 0,
                "fail_percentage": 0
            }

        scores = [s["Overall_Score"] for s in records]
        attendance = [s["Attendance_Percent"] for s in records]
        study_hours = [s["Study_Hours_Per_Week"] for s in records]

        program_scores = {}

        for program in VALID_PROGRAMS:
            program_records = [
                s for s in records if s["Program"] == program
            ]

            if program_records:
                program_scores[program] = round(
                    sum(s["Overall_Score"] for s in program_records)
                    / len(program_records),
                    2
                )

        grade_counts = {
            grade: sum(1 for s in records if s["Grade"] == grade)
            for grade in ("A", "B", "C", "D", "F")
        }

        passing = sum(1 for score in scores if score >= PASSING_SCORE)
        failing = len(scores) - passing

        return {
            "total": len(records),
            "average_score": round(sum(scores) / len(scores), 2),
            "average_attendance": round(
                sum(attendance) / len(attendance), 2
            ),
            "highest_score": max(scores),
            "lowest_score": min(scores),
            "average_study_hours": round(
                sum(study_hours) / len(study_hours), 2
            ),
            "average_by_program": program_scores,
            "grade_counts": grade_counts,
            "pass_percentage": round(
                passing / len(scores) * 100, 2
            ),
            "fail_percentage": round(
                failing / len(scores) * 100, 2
            )
        }

    def get_chart_data(self, records=None):
        """Prepare chart information from actual student records."""

        records = self.students if records is None else records

        summary = self.get_summary(records)

        return {
            "program_labels": list(
                summary["average_by_program"].keys()
            ),
            "program_averages": list(
                summary["average_by_program"].values()
            ),
            "grade_labels": list(summary["grade_counts"].keys()),
            "grade_counts": list(summary["grade_counts"].values()),
            "study_hours": [
                s["Study_Hours_Per_Week"] for s in records
            ],
            "overall_scores": [
                s["Overall_Score"] for s in records
            ]
        }

    def export_csv(self, records, output_path):
        """Export selected records to a CSV file."""

        with open(
            output_path, "w", newline="", encoding="utf-8"
        ) as file:
            writer = csv.DictWriter(
                file, fieldnames=REQUIRED_COLUMNS
            )
            writer.writeheader()
            writer.writerows(records)

        return output_path
