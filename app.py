"""
Flask backend for the AI Chatbot for Student Support project.
"""

import os
from datetime import datetime
from functools import wraps

import bcrypt
from flask import Flask, flash, jsonify, redirect, render_template, request, session, url_for

from chatbot import get_response
from database import execute_db, init_db, query_db

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "studygenie-dev-secret-key")
init_db()


def login_required(view_func):
    @wraps(view_func)
    def decorated(*args, **kwargs):
        if "student_id" not in session:
            return redirect(url_for("login"))
        return view_func(*args, **kwargs)

    return decorated


def admin_required(view_func):
    @wraps(view_func)
    def decorated(*args, **kwargs):
        if "admin_id" not in session:
            flash("Please login as admin to access this page.")
            return redirect(url_for("admin_login"))
        return view_func(*args, **kwargs)

    return decorated


@app.route("/")
def index():
    if "student_id" in session:
        return redirect(url_for("dashboard"))
    return render_template("index.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if "student_id" in session:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        rows = query_db("SELECT * FROM students WHERE email = ?", (email,))
        if rows:
            student = rows[0]
            if bcrypt.checkpw(password.encode(), student["password"].encode()):
                session.update(
                    {
                        "student_id": student["student_id"],
                        "student_name": student["name"],
                        "roll_number": student["roll_number"],
                        "branch": student["branch"],
                        "semester": student["semester"],
                    }
                )
                return redirect(url_for("dashboard"))

        flash("Invalid email or password. Please try again.")
        return redirect(url_for("login"))

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))


@app.route("/dashboard")
@login_required
def dashboard():
    student_id = session["student_id"]
    today = datetime.now().strftime("%A")

    exams = query_db(
        """
        SELECT e.exam_type, e.exam_date, e.exam_time, e.venue, c.course_name
        FROM exams e
        JOIN courses c ON e.course_id = c.course_id
        WHERE e.exam_date >= DATE('now')
        ORDER BY e.exam_date
        LIMIT 3
        """
    )
    assignments = query_db(
        """
        SELECT a.title, a.deadline, c.course_name
        FROM assignments a
        JOIN courses c ON a.course_id = c.course_id
        WHERE a.deadline >= DATETIME('now')
        ORDER BY a.deadline
        LIMIT 3
        """
    )
    announcements = query_db(
        "SELECT title, body, posted_at FROM announcements ORDER BY posted_at DESC LIMIT 4"
    )
    today_classes = query_db(
        """
        SELECT t.start_time, t.end_time, t.room, c.course_name
        FROM timetable t
        JOIN courses c ON t.course_id = c.course_id
        WHERE t.day_of_week = ?
        ORDER BY t.start_time
        """,
        (today,),
    )
    courses = query_db(
        """
        SELECT c.course_code, c.course_name, c.credits, f.name AS faculty_name
        FROM student_courses sc
        JOIN courses c ON sc.course_id = c.course_id
        JOIN faculty f ON c.faculty_id = f.faculty_id
        WHERE sc.student_id = ?
        ORDER BY c.course_code
        """,
        (student_id,),
    )

    return render_template(
        "dashboard.html",
        student=session,
        exams=exams,
        assignments=assignments,
        announcements=announcements,
        today_classes=today_classes,
        today=today,
        courses=courses,
    )


@app.route("/chat")
@login_required
def chat():
    student_id = session["student_id"]
    history = query_db(
        """
        SELECT role, message, timestamp
        FROM chat_history
        WHERE student_id = ?
        ORDER BY timestamp DESC
        LIMIT 50
        """,
        (student_id,),
    )
    return render_template("chat.html", student=session, history=list(reversed(history)))


@app.route("/api/chat", methods=["POST"])
@login_required
def api_chat():
    data = request.get_json(silent=True) or {}
    message = data.get("message", "").strip()
    if not message:
        return jsonify({"error": "Empty message"}), 400

    student_id = session["student_id"]
    execute_db(
        "INSERT INTO chat_history (student_id, role, message) VALUES (?, 'user', ?)",
        (student_id, message),
    )
    response, intent = get_response(message)
    execute_db(
        "INSERT INTO chat_history (student_id, role, message, intent) VALUES (?, 'bot', ?, ?)",
        (student_id, response, intent),
    )
    return jsonify({"response": response, "intent": intent})


@app.route("/api/dashboard-stats")
@login_required
def api_dashboard_stats():
    return jsonify(
        {
            "upcoming_exams": query_db(
                "SELECT COUNT(*) AS c FROM exams WHERE exam_date >= DATE('now')"
            )[0]["c"],
            "pending_assignments": query_db(
                "SELECT COUNT(*) AS c FROM assignments WHERE deadline >= DATETIME('now')"
            )[0]["c"],
            "total_courses": query_db("SELECT COUNT(*) AS c FROM courses")[0]["c"],
        }
    )


@app.route("/api/clear-history", methods=["POST"])
@login_required
def api_clear_history():
    execute_db("DELETE FROM chat_history WHERE student_id = ?", (session["student_id"],))
    return jsonify({"status": "cleared"})


@app.route("/admin")
def admin():
    if "admin_id" not in session:
        return redirect(url_for("admin_login"))
    return redirect(url_for("admin_dashboard"))


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if "admin_id" in session:
        return redirect(url_for("admin_dashboard"))

    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        rows = query_db("SELECT * FROM admin_users WHERE email = ?", (email,))
        if rows:
            admin_user = rows[0]
            if bcrypt.checkpw(password.encode(), admin_user["password"].encode()):
                session["admin_id"] = admin_user["admin_id"]
                session["admin_name"] = admin_user["name"]
                session["admin_role"] = admin_user["role"]
                return redirect(url_for("admin_dashboard"))

        flash("Invalid admin credentials.")
        return redirect(url_for("admin_login"))

    return render_template("admin.html", page="login")


@app.route("/admin/logout")
def admin_logout():
    session.pop("admin_id", None)
    session.pop("admin_name", None)
    session.pop("admin_role", None)
    return redirect(url_for("admin_login"))


@app.route("/admin/dashboard")
@admin_required
def admin_dashboard():
    exams = query_db(
        """
        SELECT e.exam_id, c.course_name, e.exam_type, e.exam_date,
               e.exam_time, e.duration_min, e.venue
        FROM exams e
        JOIN courses c ON e.course_id = c.course_id
        ORDER BY e.exam_date DESC
        LIMIT 20
        """
    )
    assignments = query_db(
        """
        SELECT a.assignment_id, c.course_name, a.title, a.deadline, a.max_marks
        FROM assignments a
        JOIN courses c ON a.course_id = c.course_id
        ORDER BY a.deadline DESC
        LIMIT 20
        """
    )
    announcements = query_db("SELECT * FROM announcements ORDER BY posted_at DESC LIMIT 20")
    timetable = query_db(
        """
        SELECT t.timetable_id, c.course_name, t.day_of_week, t.start_time, t.end_time, t.room
        FROM timetable t
        JOIN courses c ON t.course_id = c.course_id
        ORDER BY t.day_of_week, t.start_time
        """
    )
    courses = query_db("SELECT course_id, course_code, course_name FROM courses ORDER BY course_code")
    students = query_db("SELECT student_id, name, email, roll_number FROM students ORDER BY name")
    chat_stats = query_db(
        """
        SELECT s.name, COUNT(ch.chat_id) AS total_chats
        FROM students s
        LEFT JOIN chat_history ch ON s.student_id = ch.student_id
        GROUP BY s.student_id
        ORDER BY total_chats DESC, s.name
        """
    )

    return render_template(
        "admin.html",
        page="dashboard",
        admin=session,
        exams=exams,
        assignments=assignments,
        announcements=announcements,
        timetable=timetable,
        courses=courses,
        students=students,
        chat_stats=chat_stats,
    )


@app.route("/api/admin/add-exam", methods=["POST"])
@admin_required
def api_admin_add_exam():
    data = request.get_json(silent=True) or {}
    required = ["course_id", "exam_type", "exam_date", "exam_time", "duration_min", "venue"]
    if not all(data.get(field) for field in required):
        return jsonify({"error": "All fields are required"}), 400

    exam_id = execute_db(
        """
        INSERT INTO exams (course_id, exam_type, exam_date, exam_time, duration_min, venue)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            data["course_id"],
            data["exam_type"],
            data["exam_date"],
            data["exam_time"],
            data["duration_min"],
            data["venue"],
        ),
    )
    return jsonify({"success": True, "exam_id": exam_id})


@app.route("/api/admin/add-assignment", methods=["POST"])
@admin_required
def api_admin_add_assignment():
    data = request.get_json(silent=True) or {}
    required = ["course_id", "title", "deadline", "max_marks"]
    if not all(data.get(field) for field in required):
        return jsonify({"error": "All fields are required"}), 400

    assignment_id = execute_db(
        """
        INSERT INTO assignments (course_id, title, description, deadline, max_marks, submission_mode)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            data["course_id"],
            data["title"],
            data.get("description", ""),
            data["deadline"],
            data["max_marks"],
            data.get("submission_mode", "Online"),
        ),
    )
    return jsonify({"success": True, "assignment_id": assignment_id})


@app.route("/api/admin/add-announcement", methods=["POST"])
@admin_required
def api_admin_add_announcement():
    data = request.get_json(silent=True) or {}
    if not data.get("title") or not data.get("body"):
        return jsonify({"error": "Title and body are required"}), 400

    announcement_id = execute_db(
        "INSERT INTO announcements (title, body, course_id) VALUES (?, ?, ?)",
        (data["title"], data["body"], data.get("course_id") or None),
    )
    return jsonify({"success": True, "announcement_id": announcement_id})


@app.route("/api/admin/add-timetable", methods=["POST"])
@admin_required
def api_admin_add_timetable():
    data = request.get_json(silent=True) or {}
    required = ["course_id", "day_of_week", "start_time", "end_time", "room", "semester"]
    if not all(data.get(field) for field in required):
        return jsonify({"error": "All fields are required"}), 400

    timetable_id = execute_db(
        """
        INSERT INTO timetable (course_id, day_of_week, start_time, end_time, room, semester)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            data["course_id"],
            data["day_of_week"],
            data["start_time"],
            data["end_time"],
            data["room"],
            data["semester"],
        ),
    )
    return jsonify({"success": True, "timetable_id": timetable_id})


@app.route("/api/admin/delete-exam/<int:exam_id>", methods=["DELETE"])
@admin_required
def api_admin_delete_exam(exam_id):
    execute_db("DELETE FROM exams WHERE exam_id = ?", (exam_id,))
    return jsonify({"success": True})


@app.route("/api/admin/delete-assignment/<int:assignment_id>", methods=["DELETE"])
@admin_required
def api_admin_delete_assignment(assignment_id):
    execute_db("DELETE FROM assignments WHERE assignment_id = ?", (assignment_id,))
    return jsonify({"success": True})


@app.route("/api/admin/delete-announcement/<int:ann_id>", methods=["DELETE"])
@admin_required
def api_admin_delete_announcement(ann_id):
    execute_db("DELETE FROM announcements WHERE announcement_id = ?", (ann_id,))
    return jsonify({"success": True})


@app.route("/api/admin/delete-timetable/<int:timetable_id>", methods=["DELETE"])
@admin_required
def api_admin_delete_timetable(timetable_id):
    execute_db("DELETE FROM timetable WHERE timetable_id = ?", (timetable_id,))
    return jsonify({"success": True})


if __name__ == "__main__":
    app.run(
        debug=os.getenv("FLASK_DEBUG", "1") == "1",
        port=int(os.getenv("PORT", "5000")),
    )
