
import os

from flask import Flask, render_template, request, send_file, redirect, url_for

from student_data import (
    students,
    save_students,
    search_students,
    filter_students,
    get_score_summary
)

from instructor_data import (
    load_instructor_students,
    search_instructor_students,
    filter_instructor_students,
    get_instructor_summary
)

from reports import get_score_color

from academic_data import AcademicDataset, VALID_PROGRAMS


app = Flask(__name__)

PASSING_SCORE = 535

academic_dataset = AcademicDataset()


# --------------------------------------------------
# HOME PAGE
# --------------------------------------------------

@app.route("/")
def home():
    summary = get_score_summary()
    return render_template("home.html", summary=summary)


# --------------------------------------------------
# INSTRUCTOR DATASET
# --------------------------------------------------

@app.route("/instructor-data")
def instructor_data():
    message = ""

    try:
        instructor_students = load_instructor_students()
        summary = get_instructor_summary()

        search_term = request.args.get("search_term", "").strip()
        minimum_score = request.args.get("minimum_score", "").strip()

        if search_term:
            instructor_students = search_instructor_students(search_term)

        elif minimum_score:
            try:
                score = float(minimum_score)

                if not 0 <= score <= 100:
                    raise ValueError

                instructor_students = filter_instructor_students(score)

            except ValueError:
                message = "Enter a valid score between 0 and 100."
                instructor_students = []

        return render_template(
            "instructor_data.html",
            students=instructor_students,
            summary=summary,
            message=message,
            search_term=search_term,
            minimum_score=minimum_score
        )

    except (FileNotFoundError, ValueError) as error:
        return f"Unable to load instructor dataset: {error}", 400


# --------------------------------------------------
# TABE STUDENT SELECTION
# --------------------------------------------------

@app.route("/students", methods=["GET", "POST"])
def student_selection():
    message = ""
    displayed_students = students

    if request.method == "POST":
        student_id = request.form.get("student_id", "").strip()

        if not student_id:
            message = "Please enter a student ID."

        elif not student_id.isdigit() or len(student_id) != 6:
            message = "Student ID must contain exactly six digits."

        elif student_id not in students:
            message = "Student not found. Please try again."

        else:
            return render_template(
                "progress.html",
                student=students[student_id],
                student_id=student_id,
                get_score_color=get_score_color,
                passing_score=PASSING_SCORE
            )

    search_term = request.args.get("search_term", "").strip()
    subject = request.args.get("subject", "")
    minimum_score = request.args.get("minimum_score", "").strip()

    if search_term:
        displayed_students = search_students(search_term)

    elif subject in ("reading", "math", "language") and minimum_score:
        try:
            displayed_students = filter_students(subject, minimum_score)
        except ValueError:
            message = "Please enter a valid score."
            displayed_students = {}

    return render_template(
        "students.html",
        message=message,
        students=displayed_students
    )


# --------------------------------------------------
# ADD TABE STUDENT
# --------------------------------------------------

@app.route("/add_student", methods=["GET", "POST"])
def add_student():
    message = ""

    if request.method == "POST":
        student_id = request.form.get("student_id", "").strip()
        first_name = request.form.get("first_name", "").strip()
        last_name = request.form.get("last_name", "").strip()

        if not student_id.isdigit() or len(student_id) != 6:
            message = "Student ID must contain exactly six digits."

        elif not first_name or not last_name:
            message = "Please enter both first and last names."

        elif student_id in students:
            message = "That student ID already exists."

        else:
            students[student_id] = {
                "name": first_name + " " + last_name,
                "scores": []
            }

            save_students(students)
            message = "Student added successfully!"

    return render_template("add_student.html", message=message)


# --------------------------------------------------
# ADD TABE SCORE
# --------------------------------------------------

@app.route("/add_score/<student_id>", methods=["GET", "POST"])
def add_score(student_id):
    if student_id not in students:
        return render_template(
            "students.html",
            message="Student not found. Please select a student.",
            students=students
        )

    message = ""

    if request.method == "POST":
        test_date = request.form.get("test_date", "").strip()
        reading = request.form.get("reading", "").strip()
        math = request.form.get("math", "").strip()
        language = request.form.get("language", "").strip()

        if not test_date:
            message = "Please enter a test date."

        elif not reading.isdigit() or not math.isdigit() or not language.isdigit():
            message = "Please enter valid whole-number scores."

        elif not all(
            0 <= int(score) <= 800
            for score in (reading, math, language)
        ):
            message = "Scores must be between 0 and 800."

        else:
            students[student_id]["scores"].append({
                "date": test_date,
                "reading": int(reading),
                "math": int(math),
                "language": int(language)
            })

            save_students(students)
            message = "TABE scores saved successfully!"

    return render_template(
        "add_score.html",
        student=students[student_id],
        student_id=student_id,
        message=message
    )


# --------------------------------------------------
# TABE STUDENT PROGRESS
# --------------------------------------------------

@app.route("/progress/<student_id>")
def progress(student_id):
    if student_id not in students:
        return render_template(
            "students.html",
            message="Student not found. Please select a student.",
            students=students
        )

    return render_template(
        "progress.html",
        student=students[student_id],
        student_id=student_id,
        get_score_color=get_score_color,
        passing_score=PASSING_SCORE
    )


# --------------------------------------------------
# MILESTONE 5 ACADEMIC DATASET
# --------------------------------------------------

@app.route("/academic-data")
def academic_data():
    try:
        records = academic_dataset.load_data()

        search_id = request.args.get("search_id", "").strip()
        program = request.args.get("program", "").strip()
        academic_year = request.args.get("academic_year", "").strip()
        grade = request.args.get("grade", "").strip()
        sort_by = request.args.get("sort_by", "").strip()
        order = request.args.get("order", "ascending")

        # Search by Student ID
        if search_id:
            records = [
                student for student in records
                if search_id.upper() in student["Student_ID"].upper()
            ]

        # Filter by program
        if program:
            records = [
                student for student in records
                if student["Program"] == program
            ]

        # Filter by academic year
        if academic_year:
            year = int(academic_year)

            if year not in (1, 2, 3, 4):
                raise ValueError("Academic year must be 1 through 4.")

            records = [
                student for student in records
                if student["Academic_Year"] == year
            ]

        # Filter by grade
        if grade:
            if grade.upper() not in ("A", "B", "C", "D", "F"):
                raise ValueError("Invalid grade.")

            records = [
                student for student in records
                if student["Grade"] == grade.upper()
            ]

        # Sort records
        if sort_by:
            records = academic_dataset.sort_students(
                records, sort_by, order
            )

        summary = academic_dataset.get_summary(records)
        charts = academic_dataset.get_chart_data(records)

        return render_template(
            "academic_data.html",
            students=records,
            summary=summary,
            charts=charts,
            programs=VALID_PROGRAMS,
            search_id=search_id,
            selected_program=program,
            selected_year=academic_year,
            selected_grade=grade,
            selected_sort=sort_by,
            selected_order=order,
            error_message="",
            skipped_rows=academic_dataset.skipped_rows,
            duplicate_rows=academic_dataset.duplicate_rows
        )

    except (FileNotFoundError, ValueError, TypeError) as error:
        return f"Unable to process academic dataset: {error}", 400


# --------------------------------------------------
# RESET ACADEMIC DATASET FILTERS
# --------------------------------------------------

@app.route("/academic-data/reset")
def reset_academic_data():
    return redirect(url_for("academic_data"))


# --------------------------------------------------
# EXPORT FILTERED ACADEMIC RECORDS
# --------------------------------------------------

@app.route("/export-academic-data")
def export_academic_data():
    try:
        records = academic_dataset.load_data()

        search_id = request.args.get("search_id", "").strip()
        program = request.args.get("program", "").strip()
        academic_year = request.args.get("academic_year", "").strip()
        grade = request.args.get("grade", "").strip()
        sort_by = request.args.get("sort_by", "").strip()
        order = request.args.get("order", "ascending")

        if search_id:
            records = [
                student for student in records
                if search_id.upper() in student["Student_ID"].upper()
            ]

        if program:
            records = [
                student for student in records
                if student["Program"] == program
            ]

        if academic_year:
            year = int(academic_year)

            if year not in (1, 2, 3, 4):
                raise ValueError("Academic year must be 1 through 4.")

            records = [
                student for student in records
                if student["Academic_Year"] == year
            ]

        if grade:
            if grade.upper() not in ("A", "B", "C", "D", "F"):
                raise ValueError("Invalid grade.")

            records = [
                student for student in records
                if student["Grade"] == grade.upper()
            ]

        if sort_by:
            records = academic_dataset.sort_students(
                records, sort_by, order
            )

        if not records:
            return "There are no records to export.", 400

        output_path = os.path.join(
            os.path.dirname(__file__),
            "filtered_student_records.csv"
        )

        academic_dataset.export_csv(records, output_path)

        return send_file(
            output_path,
            as_attachment=True,
            download_name="filtered_student_records.csv",
            mimetype="text/csv"
        )

    except (FileNotFoundError, ValueError, TypeError) as error:
        return f"Unable to export records: {error}", 400


# --------------------------------------------------
# RUN APPLICATION
# --------------------------------------------------

if __name__ == "__main__":
    app.run(port=5001, debug=False, use_reloader=False)
