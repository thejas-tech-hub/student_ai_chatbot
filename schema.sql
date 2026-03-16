-- ============================================================
--  AI Chatbot for Student Support  |  Database Schema v2
--  DBMS Mini Project — Upgraded
-- ============================================================

PRAGMA foreign_keys = ON;

-- ─────────────────────────────────────────
-- 1. students
-- ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS students (
    student_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    name         TEXT    NOT NULL,
    email        TEXT    NOT NULL UNIQUE,
    password     TEXT    NOT NULL,
    roll_number  TEXT    NOT NULL UNIQUE,
    branch       TEXT    NOT NULL,
    semester     INTEGER NOT NULL CHECK (semester BETWEEN 1 AND 8),
    created_at   DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- ─────────────────────────────────────────
-- 2. admin_users
-- ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS admin_users (
    admin_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT    NOT NULL,
    email       TEXT    NOT NULL UNIQUE,
    password    TEXT    NOT NULL,
    role        TEXT    NOT NULL DEFAULT 'admin',
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- ─────────────────────────────────────────
-- 3. faculty
-- ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS faculty (
    faculty_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    name         TEXT    NOT NULL,
    email        TEXT    NOT NULL UNIQUE,
    phone        TEXT,
    department   TEXT    NOT NULL,
    designation  TEXT    NOT NULL
);

-- ─────────────────────────────────────────
-- 4. courses
-- ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS courses (
    course_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    course_code  TEXT    NOT NULL UNIQUE,
    course_name  TEXT    NOT NULL,
    credits      INTEGER NOT NULL,
    semester     INTEGER NOT NULL,
    faculty_id   INTEGER NOT NULL,
    description  TEXT,
    FOREIGN KEY (faculty_id) REFERENCES faculty(faculty_id)
        ON DELETE RESTRICT ON UPDATE CASCADE
);

-- ─────────────────────────────────────────
-- 5. exams
-- ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS exams (
    exam_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    course_id    INTEGER NOT NULL,
    exam_type    TEXT    NOT NULL CHECK (exam_type IN ('Mid-Term','End-Term','Quiz','Lab')),
    exam_date    DATE    NOT NULL,
    exam_time    TEXT    NOT NULL,
    duration_min INTEGER NOT NULL,
    venue        TEXT    NOT NULL,
    FOREIGN KEY (course_id) REFERENCES courses(course_id)
        ON DELETE CASCADE ON UPDATE CASCADE
);

-- ─────────────────────────────────────────
-- 6. assignments
-- ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS assignments (
    assignment_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    course_id       INTEGER NOT NULL,
    title           TEXT    NOT NULL,
    description     TEXT,
    deadline        DATETIME NOT NULL,
    max_marks       INTEGER NOT NULL DEFAULT 100,
    submission_mode TEXT    NOT NULL DEFAULT 'Online',
    FOREIGN KEY (course_id) REFERENCES courses(course_id)
        ON DELETE CASCADE ON UPDATE CASCADE
);

-- ─────────────────────────────────────────
-- 7. timetable
-- ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS timetable (
    timetable_id INTEGER PRIMARY KEY AUTOINCREMENT,
    course_id    INTEGER NOT NULL,
    day_of_week  TEXT    NOT NULL CHECK (day_of_week IN
                    ('Monday','Tuesday','Wednesday','Thursday','Friday','Saturday')),
    start_time   TEXT    NOT NULL,
    end_time     TEXT    NOT NULL,
    room         TEXT    NOT NULL,
    semester     INTEGER NOT NULL,
    FOREIGN KEY (course_id) REFERENCES courses(course_id)
        ON DELETE CASCADE ON UPDATE CASCADE
);

-- ─────────────────────────────────────────
-- 8. announcements
-- ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS announcements (
    announcement_id INTEGER PRIMARY KEY AUTOINCREMENT,
    title           TEXT    NOT NULL,
    body            TEXT    NOT NULL,
    posted_by       INTEGER,
    course_id       INTEGER,
    posted_at       DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (posted_by)  REFERENCES faculty(faculty_id) ON DELETE SET NULL,
    FOREIGN KEY (course_id)  REFERENCES courses(course_id)  ON DELETE SET NULL
);

-- ─────────────────────────────────────────
-- 9. chat_history
-- ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS chat_history (
    chat_id        INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id     INTEGER NOT NULL,
    role           TEXT    NOT NULL CHECK (role IN ('user','bot')),
    message        TEXT    NOT NULL,
    intent         TEXT,
    timestamp      DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES students(student_id)
        ON DELETE CASCADE ON UPDATE CASCADE
);

-- ─────────────────────────────────────────
-- 10. student_courses  (enrollment junction)
-- ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS student_courses (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id   INTEGER NOT NULL,
    course_id    INTEGER NOT NULL,
    enrolled_at  DATETIME DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (student_id, course_id),
    FOREIGN KEY (student_id) REFERENCES students(student_id)
        ON DELETE CASCADE ON UPDATE CASCADE,
    FOREIGN KEY (course_id)  REFERENCES courses(course_id)
        ON DELETE CASCADE ON UPDATE CASCADE
);

-- ─────────────────────────────────────────
-- Indexes for query performance
-- ─────────────────────────────────────────
CREATE INDEX IF NOT EXISTS idx_exams_date       ON exams(exam_date);
CREATE INDEX IF NOT EXISTS idx_assignments_dl   ON assignments(deadline);
CREATE INDEX IF NOT EXISTS idx_timetable_day    ON timetable(day_of_week);
CREATE INDEX IF NOT EXISTS idx_chat_student     ON chat_history(student_id);
CREATE INDEX IF NOT EXISTS idx_announce_date    ON announcements(posted_at);
