
# TABE Student Progress Tracker

## Project Overview
This Flask website helps adult education staff review TABE student progress and analyze an additional instructor-provided student dataset.

## Features
- View TABE student records.
- Search TABE students by name or ID.
- Filter TABE students by subject and minimum score.
- View individual student progress and score charts.
- Add students and enter new TABE scores.
- Display instructor-provided CSV records.
- Search instructor records by name or ID.
- Filter instructor records by minimum score.
- Display statistical summaries.
- Display a scatter chart comparing study hours and student scores.
- Validate user input and handle missing or invalid data.

## Datasets

### TABE Student Data
Stored in `students.json`.

TABE scores are kept on their own scoring scale. The passing score used by this project is 535.

### Instructor Dataset
Stored in `students.csv`.

The CSV file contains:
- id
- name
- score
- study_hours

Instructor dataset scores range from 0 to 100. These scores are kept separate from TABE scores.

## Running the Application

1. Open the project folder in VS Code.
2. Open the terminal.
3. Install the required packages:

   `python -m pip install -r requirements.txt`

4. Start the application:

   `python app.py`

5. Open this address in your browser:

   `http://127.0.0.1:5001/`

## Project Files
- `app.py` – Flask application and website routes.
- `student_data.py` – TABE student data operations.
- `instructor_data.py` – Instructor CSV loading, searching, filtering, and summaries.
- `reports.py` – TABE score color classifications.
- `students.json` – TABE student records.
- `students.csv` – Instructor-provided dataset.
- `templates/` – HTML website pages.
- `static/` – Website styling.

## Data Validation
The application checks student information and score entries. Invalid instructor CSV records are skipped, duplicate IDs are ignored, and instructor scores must be between 0 and 100. Invalid search and filter inputs receive feedback.

## Technology
- Python
- Flask
- HTML
- CSS
- JavaScript
- Chart.js
- CSV and JSON data files
