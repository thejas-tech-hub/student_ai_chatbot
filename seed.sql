-- ============================================================
--  AI Chatbot for Student Support  |  Seed / Sample Data v2
-- ============================================================

PRAGMA foreign_keys = ON;

-- ─── admin_users ────────────────────────────────────────────
-- Passwords are plain-text here; database.py hashes them on first run
INSERT INTO admin_users (name, email, password, role) VALUES
 ('Super Admin', 'admin@college.edu', 'admin123', 'superadmin'),
 ('Dr. Riya Sharma', 'riya.admin@college.edu', 'faculty123', 'admin');

-- ─── faculty ───────────────────────────────────────────────
INSERT INTO faculty (name, email, phone, department, designation) VALUES
 ('Dr. Riya Sharma',    'riya.sharma@college.edu',    '9876543210', 'Computer Science', 'Professor'),
 ('Prof. Anil Mehta',   'anil.mehta@college.edu',     '9876543211', 'Computer Science', 'Associate Professor'),
 ('Dr. Sunita Verma',   'sunita.verma@college.edu',   '9876543212', 'Computer Science', 'Assistant Professor'),
 ('Prof. Kiran Patel',  'kiran.patel@college.edu',    '9876543213', 'Computer Science', 'Associate Professor'),
 ('Dr. Rajesh Kumar',   'rajesh.kumar@college.edu',   '9876543214', 'Computer Science', 'Professor');

-- ─── courses ───────────────────────────────────────────────
INSERT INTO courses (course_code, course_name, credits, semester, faculty_id, description) VALUES
 ('CS301', 'Database Management Systems',  4, 3, 1, 'Fundamentals of relational databases, SQL, normalization, transactions.'),
 ('CS302', 'Artificial Intelligence',      4, 3, 2, 'Search algorithms, knowledge representation, machine learning basics.'),
 ('CS303', 'Operating Systems',            4, 3, 3, 'Process management, memory management, file systems, scheduling.'),
 ('CS304', 'Computer Networks',            3, 3, 4, 'OSI model, TCP/IP, routing, network security basics.'),
 ('CS305', 'Software Engineering',         3, 3, 5, 'SDLC, Agile, UML, testing, project management.');

-- ─── students ──────────────────────────────────────────────
-- Passwords plain-text; hashed by database.py init_db()
INSERT INTO students (name, email, password, roll_number, branch, semester) VALUES
 ('Thejas Kumar',  'thejas@student.edu',  'password123', 'CS21001', 'Computer Science', 3),
 ('Priya Singh',   'priya@student.edu',   'password123', 'CS21002', 'Computer Science', 3),
 ('Arun Nair',     'arun@student.edu',    'password123', 'CS21003', 'Computer Science', 3);

-- ─── exams ─────────────────────────────────────────────────
INSERT INTO exams (course_id, exam_type, exam_date, exam_time, duration_min, venue) VALUES
 (1, 'Mid-Term',  '2026-04-10', '09:00 AM', 120, 'Hall A - Room 101'),
 (2, 'Mid-Term',  '2026-04-11', '11:00 AM', 120, 'Hall B - Room 202'),
 (3, 'Mid-Term',  '2026-04-12', '02:00 PM', 120, 'Hall A - Room 103'),
 (4, 'Mid-Term',  '2026-04-14', '09:00 AM',  90, 'Hall C - Room 305'),
 (5, 'Mid-Term',  '2026-04-15', '11:00 AM',  90, 'Hall B - Room 204'),
 (1, 'End-Term',  '2026-05-20', '09:00 AM', 180, 'Exam Hall 1'),
 (2, 'End-Term',  '2026-05-22', '09:00 AM', 180, 'Exam Hall 1'),
 (3, 'End-Term',  '2026-05-24', '09:00 AM', 180, 'Exam Hall 2'),
 (4, 'End-Term',  '2026-05-26', '09:00 AM', 180, 'Exam Hall 2'),
 (5, 'End-Term',  '2026-05-28', '09:00 AM', 180, 'Exam Hall 3'),
 (1, 'Quiz',      '2026-03-25', '10:00 AM',  30, 'Classroom 201'),
 (2, 'Quiz',      '2026-03-26', '10:00 AM',  30, 'Classroom 202');

-- ─── assignments ───────────────────────────────────────────
INSERT INTO assignments (course_id, title, description, deadline, max_marks, submission_mode) VALUES
 (1, 'ER Diagram Design',        'Draw an ER diagram for a hospital management system.',              '2026-03-22 23:59:00', 20, 'Online'),
 (1, 'SQL Query Lab Report',     'Write SQL queries for the given problem statements.',               '2026-04-01 23:59:00', 30, 'Online'),
 (2, 'AI Search Algorithms',     'Implement BFS, DFS and A* in Python.',                             '2026-03-28 23:59:00', 25, 'Online'),
 (2, 'Mini ML Project',          'Build a simple classifier using a dataset of your choice.',         '2026-04-10 23:59:00', 50, 'Online'),
 (3, 'Shell Scripting Lab',      'Write shell scripts for process scheduling simulation.',            '2026-03-30 23:59:00', 20, 'Online'),
 (4, 'Network Topology Design',  'Design a LAN topology using Cisco Packet Tracer.',                  '2026-04-05 23:59:00', 25, 'Online'),
 (5, 'SRS Document',             'Write a Software Requirements Specification for a library system.', '2026-03-25 23:59:00', 30, 'Online');

-- ─── timetable ─────────────────────────────────────────────
INSERT INTO timetable (course_id, day_of_week, start_time, end_time, room, semester) VALUES
 (1, 'Monday',    '09:00', '10:00', 'Room 201', 3),
 (1, 'Wednesday', '11:00', '12:00', 'Room 201', 3),
 (1, 'Friday',    '09:00', '10:00', 'Lab 301',  3),
 (2, 'Tuesday',   '10:00', '11:00', 'Room 202', 3),
 (2, 'Thursday',  '10:00', '11:00', 'Room 202', 3),
 (3, 'Monday',    '11:00', '12:00', 'Room 203', 3),
 (3, 'Wednesday', '09:00', '10:00', 'Room 203', 3),
 (3, 'Saturday',  '10:00', '12:00', 'Lab 302',  3),
 (4, 'Tuesday',   '02:00', '03:00', 'Room 204', 3),
 (4, 'Friday',    '11:00', '12:00', 'Room 204', 3),
 (5, 'Thursday',  '02:00', '03:00', 'Room 205', 3),
 (5, 'Friday',    '02:00', '03:00', 'Room 205', 3);

-- ─── announcements ─────────────────────────────────────────
INSERT INTO announcements (title, body, posted_by, course_id) VALUES
 ('Mid-Term Exam Schedule Released',
  'Mid-term exams are scheduled from April 10 to April 15. Check the exam schedule for details.',
  NULL, NULL),
 ('DBMS Lab Cancelled on 20th March',
  'The DBMS lab session on March 20th is cancelled due to faculty meeting. A makeup class will be announced.',
  1, 1),
 ('AI Assignment Deadline Extended',
  'The Mini ML Project deadline has been extended to April 10th. Submit via the college portal.',
  2, 2),
 ('College Holiday – March 21',
  'College will remain closed on March 21st for Holi. All classes and lab sessions are cancelled.',
  NULL, NULL),
 ('Result Declaration – Previous Semester',
  'Results for the previous semester are now available on the student portal. Login to check your grades.',
  NULL, NULL);

-- ─── student_courses (enrollment) ──────────────────────────
INSERT INTO student_courses (student_id, course_id) VALUES
 (1,1),(1,2),(1,3),(1,4),(1,5),
 (2,1),(2,2),(2,3),(2,4),(2,5),
 (3,1),(3,2),(3,3),(3,4),(3,5);
