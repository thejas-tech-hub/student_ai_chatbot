"""
Rule-based chatbot logic for StudyGenie.
"""

import re
from datetime import datetime

from database import query_db

INTENT_PATTERNS = {
    "exam_query": ["exam", "test", "quiz", "examination", "exam date", "exam time", "mid term", "midterm", "end term", "final exam", "hall ticket", "exam schedule", "when is the exam"],
    "assignment_query": ["assignment", "deadline", "submission", "due", "due date", "homework", "project", "lab report", "submit", "pending"],
    "faculty_query": ["faculty", "teacher", "professor", "who teaches", "instructor", "contact", "email", "phone", "dr", "prof", "lecturer"],
    "course_query": ["course", "subject", "syllabus", "curriculum", "credits", "about the course", "course info", "course details", "what is"],
    "timetable_query": ["timetable", "time table", "class", "lecture", "schedule", "class timing", "room", "slot", "when is class"],
    "announcement_query": ["announcement", "notice", "news", "update", "latest", "holiday", "cancelled", "postponed", "notification", "bulletin"],
    "greeting": ["hi", "hello", "hey", "good morning", "good afternoon", "good evening", "howdy", "what's up"],
    "help": ["help", "what can you do", "how to use", "commands", "options", "features", "assist", "support", "guide"],
}

COURSE_ALIASES = {
    "database management systems": "Database Management Systems",
    "database management": "Database Management Systems",
    "database": "Database Management Systems",
    "dbms": "Database Management Systems",
    "artificial intelligence": "Artificial Intelligence",
    "ai": "Artificial Intelligence",
    "operating systems": "Operating Systems",
    "operating system": "Operating Systems",
    "os": "Operating Systems",
    "computer networks": "Computer Networks",
    "network": "Computer Networks",
    "cn": "Computer Networks",
    "software engineering": "Software Engineering",
    "software": "Software Engineering",
    "se": "Software Engineering",
}


def preprocess(text: str) -> str:
    """Lowercase, strip punctuation, and collapse whitespace."""
    text = text.lower()
    text = re.sub(r"[^\w\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def extract_course_name(text: str) -> str | None:
    """Return the canonical course name if a known alias appears."""
    clean = preprocess(text)
    for alias in sorted(COURSE_ALIASES, key=len, reverse=True):
        if re.search(rf"\b{re.escape(alias)}\b", clean):
            return COURSE_ALIASES[alias]
    return None


def classify_intent(text: str) -> str:
    """Score intents by keyword matches and return the best match."""
    clean = preprocess(text)
    scores = {intent: 0 for intent in INTENT_PATTERNS}

    for intent, keywords in INTENT_PATTERNS.items():
        for keyword in keywords:
            if keyword.lower() in clean:
                scores[intent] += 1

    best = max(scores, key=scores.get)
    return best if scores[best] > 0 else "unknown"


def fmt_date(value: str) -> str:
    try:
        return datetime.strptime(value, "%Y-%m-%d").strftime("%d %B %Y")
    except ValueError:
        return value


def fmt_datetime(value: str) -> str:
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M"):
        try:
            return datetime.strptime(value, fmt).strftime("%d %B %Y, %I:%M %p")
        except ValueError:
            continue
    return value


def handle_exam_query(text: str) -> str:
    course = extract_course_name(text)
    if course:
        rows = query_db(
            """
            SELECT e.exam_type, e.exam_date, e.exam_time, e.duration_min, e.venue, c.course_name
            FROM exams e
            JOIN courses c ON e.course_id = c.course_id
            WHERE c.course_name = ?
            ORDER BY e.exam_date
            """,
            (course,),
        )
        if not rows:
            return f"No exam records found for **{course}**."

        lines = [f"**Exams for {course}:**", ""]
        for row in rows:
            lines.append(
                f"- **{row['exam_type']}** on {fmt_date(row['exam_date'])} at {row['exam_time']} "
                f"for {row['duration_min']} minutes in {row['venue']}"
            )
        return "\n".join(lines)

    rows = query_db(
        """
        SELECT e.exam_type, e.exam_date, e.exam_time, e.venue, c.course_name
        FROM exams e
        JOIN courses c ON e.course_id = c.course_id
        WHERE e.exam_date >= DATE('now')
        ORDER BY e.exam_date
        LIMIT 6
        """
    )
    if not rows:
        return "No upcoming exams found in the database."

    lines = ["**Upcoming Exams:**", ""]
    for row in rows:
        lines.append(
            f"- **{row['course_name']}** {row['exam_type']} on {fmt_date(row['exam_date'])} "
            f"at {row['exam_time']} in {row['venue']}"
        )
    return "\n".join(lines)


def handle_assignment_query(text: str) -> str:
    course = extract_course_name(text)
    if course:
        rows = query_db(
            """
            SELECT a.title, a.description, a.deadline, a.max_marks, a.submission_mode, c.course_name
            FROM assignments a
            JOIN courses c ON a.course_id = c.course_id
            WHERE c.course_name = ?
            ORDER BY a.deadline
            """,
            (course,),
        )
        if not rows:
            return f"No assignments found for **{course}**."

        lines = [f"**Assignments for {course}:**", ""]
        for row in rows:
            lines.append(
                f"- **{row['title']}** due {fmt_datetime(row['deadline'])} "
                f"| marks: {row['max_marks']} | mode: {row['submission_mode']}"
            )
        return "\n".join(lines)

    rows = query_db(
        """
        SELECT a.title, a.deadline, a.max_marks, c.course_name
        FROM assignments a
        JOIN courses c ON a.course_id = c.course_id
        WHERE a.deadline >= DATETIME('now')
        ORDER BY a.deadline
        LIMIT 6
        """
    )
    if not rows:
        return "No upcoming assignments found."

    lines = ["**Upcoming Assignments:**", ""]
    for row in rows:
        lines.append(
            f"- **{row['course_name']}**: {row['title']} due {fmt_datetime(row['deadline'])} "
            f"| marks: {row['max_marks']}"
        )
    return "\n".join(lines)


def handle_faculty_query(text: str) -> str:
    course = extract_course_name(text)
    if course:
        rows = query_db(
            """
            SELECT f.name, f.email, f.phone, f.designation, f.department
            FROM faculty f
            JOIN courses c ON c.faculty_id = f.faculty_id
            WHERE c.course_name = ?
            """,
            (course,),
        )
        if not rows:
            return f"No faculty found for **{course}**."

        row = rows[0]
        return (
            f"**Faculty for {course}:**\n\n"
            f"- Name: {row['name']}\n"
            f"- Designation: {row['designation']}\n"
            f"- Email: {row['email']}\n"
            f"- Phone: {row['phone']}\n"
            f"- Department: {row['department']}"
        )

    rows = query_db("SELECT name, email, phone, designation, department FROM faculty")
    if not rows:
        return "No faculty records found."

    lines = ["**Faculty Directory:**", ""]
    for row in rows:
        lines.append(
            f"- **{row['name']}** ({row['designation']}) | {row['email']} | {row['phone']}"
        )
    return "\n".join(lines)


def handle_course_query(text: str) -> str:
    course = extract_course_name(text)
    if course:
        rows = query_db(
            """
            SELECT c.course_code, c.course_name, c.credits, c.semester, c.description,
                   f.name AS faculty_name
            FROM courses c
            JOIN faculty f ON c.faculty_id = f.faculty_id
            WHERE c.course_name = ?
            """,
            (course,),
        )
        if not rows:
            return f"No details found for **{course}**."

        row = rows[0]
        return (
            f"**{row['course_name']}** ({row['course_code']})\n\n"
            f"- Credits: {row['credits']}\n"
            f"- Semester: {row['semester']}\n"
            f"- Faculty: {row['faculty_name']}\n"
            f"- Description: {row['description']}"
        )

    rows = query_db(
        """
        SELECT c.course_code, c.course_name, c.credits, f.name AS faculty_name
        FROM courses c
        JOIN faculty f ON c.faculty_id = f.faculty_id
        ORDER BY c.course_code
        """
    )
    if not rows:
        return "No course records found."

    lines = ["**Available Courses:**", ""]
    for row in rows:
        lines.append(
            f"- **{row['course_name']}** ({row['course_code']}) | {row['credits']} credits "
            f"| faculty: {row['faculty_name']}"
        )
    return "\n".join(lines)


def handle_timetable_query(text: str) -> str:
    course = extract_course_name(text)
    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
    day_hit = next((day for day in days if day.lower() in text.lower()), None)
    order_case = """
        CASE t.day_of_week
            WHEN 'Monday' THEN 1
            WHEN 'Tuesday' THEN 2
            WHEN 'Wednesday' THEN 3
            WHEN 'Thursday' THEN 4
            WHEN 'Friday' THEN 5
            WHEN 'Saturday' THEN 6
        END
    """

    if course:
        rows = query_db(
            f"""
            SELECT t.day_of_week, t.start_time, t.end_time, t.room
            FROM timetable t
            JOIN courses c ON t.course_id = c.course_id
            WHERE c.course_name = ?
            ORDER BY {order_case}, t.start_time
            """,
            (course,),
        )
        if not rows:
            return f"No timetable found for **{course}**."

        lines = [f"**Timetable for {course}:**", ""]
        for row in rows:
            lines.append(
                f"- {row['day_of_week']}: {row['start_time']} to {row['end_time']} in {row['room']}"
            )
        return "\n".join(lines)

    if day_hit:
        rows = query_db(
            """
            SELECT t.day_of_week, t.start_time, t.end_time, t.room, c.course_name
            FROM timetable t
            JOIN courses c ON t.course_id = c.course_id
            WHERE t.day_of_week = ?
            ORDER BY t.start_time
            """,
            (day_hit,),
        )
        if not rows:
            return f"No classes found on **{day_hit}**."

        lines = [f"**Classes on {day_hit}:**", ""]
        for row in rows:
            lines.append(
                f"- **{row['course_name']}**: {row['start_time']} to {row['end_time']} in {row['room']}"
            )
        return "\n".join(lines)

    rows = query_db(
        f"""
        SELECT t.day_of_week, t.start_time, t.end_time, t.room, c.course_name
        FROM timetable t
        JOIN courses c ON t.course_id = c.course_id
        ORDER BY {order_case}, t.start_time
        """
    )
    if not rows:
        return "No timetable records found."

    lines = ["**Weekly Timetable:**", ""]
    current_day = None
    for row in rows:
        if row["day_of_week"] != current_day:
            current_day = row["day_of_week"]
            lines.append(f"**{current_day}**")
        lines.append(
            f"- {row['course_name']}: {row['start_time']} to {row['end_time']} in {row['room']}"
        )
    return "\n".join(lines)


def handle_announcement_query() -> str:
    rows = query_db(
        """
        SELECT a.title, a.body, a.posted_at, f.name AS faculty_name
        FROM announcements a
        LEFT JOIN faculty f ON a.posted_by = f.faculty_id
        ORDER BY a.posted_at DESC
        LIMIT 5
        """
    )
    if not rows:
        return "No recent announcements."

    lines = ["**Latest Announcements:**", ""]
    for row in rows:
        author = f" by {row['faculty_name']}" if row["faculty_name"] else ""
        lines.append(f"- **{row['title']}**{author}\n  {row['body']}")
    return "\n".join(lines)


def handle_greeting() -> str:
    return (
        "Hello. I am **StudyGenie**, your student support assistant.\n\n"
        "You can ask about exams, assignments, faculty contacts, courses, timetable, and announcements."
    )


def handle_help() -> str:
    return (
        "**Example queries:**\n\n"
        "- `when is the dbms exam`\n"
        "- `assignment deadline for ai`\n"
        "- `who teaches operating systems`\n"
        "- `course details for networks`\n"
        "- `show timetable for monday`\n"
        "- `latest announcements`"
    )


def get_response(message: str) -> tuple[str, str]:
    """Return the generated response and detected intent."""
    intent = classify_intent(message)
    handlers = {
        "greeting": lambda: (handle_greeting(), intent),
        "help": lambda: (handle_help(), intent),
        "exam_query": lambda: (handle_exam_query(message), intent),
        "assignment_query": lambda: (handle_assignment_query(message), intent),
        "faculty_query": lambda: (handle_faculty_query(message), intent),
        "course_query": lambda: (handle_course_query(message), intent),
        "timetable_query": lambda: (handle_timetable_query(message), intent),
        "announcement_query": lambda: (handle_announcement_query(), intent),
    }
    if intent in handlers:
        return handlers[intent]()

    return (
        "I could not classify that request. Ask about exams, assignments, faculty, "
        "courses, timetable, or announcements, or type **help**.",
        "unknown",
    )
