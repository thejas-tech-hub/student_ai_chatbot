# StudyGenie – AI Chatbot for Student Support

![Python](https://img.shields.io/badge/Python-3.10-blue)
![Flask](https://img.shields.io/badge/Flask-Web%20Framework-black)
![Database](https://img.shields.io/badge/Database-SQLite-green)
![License](https://img.shields.io/badge/License-MIT-yellow)

StudyGenie is a Flask and SQLite based student support chatbot built for a DBMS mini project. It runs offline and answers student queries about exams, assignments, courses, faculty, timetable, and announcements using rule-based NLP plus relational database queries.

## Project Overview

The application provides a student portal, chatbot interface, and admin dashboard on top of a normalized academic database. Students can log in, view academic updates, and interact with the chatbot. Admin users can manage exam schedules, assignments, announcements, and timetable data.

## Demo

### Login Page
![Login](screenshots/login.png)

### Dashboard
![Dashboard](screenshots/dashboard.png)

### Chatbot Interface
![Chatbot](screenshots/chatbot.png)

### Admin Panel
![Admin](screenshots/admin.png)

## Features

- Student login with bcrypt password verification
- Rule-based chatbot for common academic queries
- Dashboard with exams, assignments, timetable, and announcements
- Admin panel for managing academic records
- SQLite database with normalized schema and foreign keys
- Chat history persistence for each student
- Fully local setup with no external AI API requirement

## Tech Stack

- Python 3
- Flask
- SQLite
- bcrypt
- HTML, CSS, and JavaScript

## Project Structure

```text
student_ai_chatbot/
|-- app.py
|-- chatbot.py
|-- database.py
|-- schema.sql
|-- seed.sql
|-- requirements.txt
|-- .gitignore
|-- README.md
|-- docs/
|   |-- er_diagram.md
|   `-- system_architecture.md
|-- static/
|   |-- css/
|   |   `-- style.css
|   |-- images/
|   |   `-- mascot.png
|   `-- js/
|       `-- chat.js
|-- templates/
|   |-- admin.html
|   |-- chat.html
|   |-- dashboard.html
|   |-- index.html
|   `-- login.html
`-- screenshots/
    |-- admin.png
    |-- chatbot.png
    |-- dashboard.png
    `-- login.png
```

Local generated files such as `database.db` and `__pycache__/` are excluded from Git.

## Database Schema Explanation

The project uses ten tables:

- `students`: student login and profile data
- `admin_users`: admin authentication records
- `faculty`: faculty directory
- `courses`: course catalog linked to faculty
- `exams`: course exam schedule
- `assignments`: assignment records and deadlines
- `timetable`: weekly schedule for classes
- `announcements`: notices for all students or course-specific updates
- `chat_history`: stored chat messages and detected intents
- `student_courses`: junction table for course enrollment

### Relationship Summary

- One faculty member teaches many courses
- One course has many exams, assignments, timetable entries, and announcements
- Students enroll in many courses through `student_courses`
- Students have many chat history records

## ER Diagram

The ER documentation is available at [docs/er_diagram.md](/c:/Users/Thejas/OneDrive/Desktop/student_ai_chatbot(github)/student_ai_chatbot/docs/er_diagram.md). It includes the Mermaid source and a description for generating `docs/er_diagram.png`.

## System Architecture

The architecture documentation is available at [docs/system_architecture.md](/c:/Users/Thejas/OneDrive/Desktop/student_ai_chatbot(github)/student_ai_chatbot/docs/system_architecture.md). It includes the architecture diagram source and a description for generating `docs/system_architecture.png`.

## Installation Steps

1. Clone the repository.
2. Create and activate a virtual environment.
3. Install dependencies.
4. Run the Flask app.

```bash
git clone <your-github-repo-url>
cd student_ai_chatbot
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
```

macOS/Linux:

```bash
source .venv/bin/activate
```

Install packages and start the server:

```bash
pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5000` in the browser.

## Demo Credentials

Student:

- Email: `thejas@student.edu`
- Password: `password123`

Admin:

- Email: `admin@college.edu`
- Password: `admin123`

## Example Chatbot Queries

- `when is the dbms exam`
- `show upcoming exams`
- `assignment deadline for ai`
- `who teaches operating systems`
- `course details for networks`
- `show timetable for monday`
- `show my timetable`
- `latest announcements`
- `help`

## SQL Notes

The database is auto-initialized from `schema.sql` and `seed.sql` if `database.db` does not exist. Both SQL files were verified by executing them in an in-memory SQLite database.

To recreate the local database manually, delete the local `database.db` file and run:

```bash
python app.py
```

## Small Professional Improvements

- Database file resolution is now path-safe
- Database initialization now works for both `python app.py` and `flask --app app run`
- Course alias detection avoids substring false positives such as `ai` inside unrelated words
- Documentation was cleaned and expanded for GitHub and mini project submission

## Suggested Future Improvements

- Move the Flask secret key into environment variables for non-demo use
- Add automated route and chatbot tests
- Add a `LICENSE` file before public GitHub upload
- Add stronger server-side validation for admin form inputs
