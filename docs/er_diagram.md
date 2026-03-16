# ER Diagram

## Mermaid Source

```mermaid
erDiagram
    STUDENTS {
        int student_id PK
        text name
        text email UK
        text password
        text roll_number UK
        text branch
        int semester
        datetime created_at
    }

    ADMIN_USERS {
        int admin_id PK
        text name
        text email UK
        text password
        text role
        datetime created_at
    }

    FACULTY {
        int faculty_id PK
        text name
        text email UK
        text phone
        text department
        text designation
    }

    COURSES {
        int course_id PK
        text course_code UK
        text course_name
        int credits
        int semester
        int faculty_id FK
        text description
    }

    EXAMS {
        int exam_id PK
        int course_id FK
        text exam_type
        date exam_date
        text exam_time
        int duration_min
        text venue
    }

    ASSIGNMENTS {
        int assignment_id PK
        int course_id FK
        text title
        text description
        datetime deadline
        int max_marks
        text submission_mode
    }

    TIMETABLE {
        int timetable_id PK
        int course_id FK
        text day_of_week
        text start_time
        text end_time
        text room
        int semester
    }

    ANNOUNCEMENTS {
        int announcement_id PK
        text title
        text body
        int posted_by FK
        int course_id FK
        datetime posted_at
    }

    CHAT_HISTORY {
        int chat_id PK
        int student_id FK
        text role
        text message
        text intent
        datetime timestamp
    }

    STUDENT_COURSES {
        int id PK
        int student_id FK
        int course_id FK
        datetime enrolled_at
    }

    FACULTY ||--o{ COURSES : teaches
    COURSES ||--o{ EXAMS : has
    COURSES ||--o{ ASSIGNMENTS : has
    COURSES ||--o{ TIMETABLE : scheduled_in
    COURSES ||--o{ ANNOUNCEMENTS : related_to
    FACULTY ||--o{ ANNOUNCEMENTS : posts
    STUDENTS ||--o{ STUDENT_COURSES : enrolls
    COURSES ||--o{ STUDENT_COURSES : enrolled_by
    STUDENTS ||--o{ CHAT_HISTORY : has
```

## Relationship Summary

- `faculty` to `courses`: one-to-many
- `courses` to `exams`: one-to-many
- `courses` to `assignments`: one-to-many
- `courses` to `timetable`: one-to-many
- `students` to `courses`: many-to-many through `student_courses`
- `students` to `chat_history`: one-to-many
- `faculty` to `announcements`: optional one-to-many
- `courses` to `announcements`: optional one-to-many

## PNG Description

Use this description to create `docs/er_diagram.png`:

"Create a clean ER diagram titled 'AI Chatbot for Student Support - Entity Relationship Diagram'. Use a light background, dark text, and professional blue-gray connector lines. Include ten entities: Students, Admin Users, Faculty, Courses, Exams, Assignments, Timetable, Announcements, Chat History, and Student Courses. Mark primary keys and foreign keys clearly. Show one-to-many relationships from Faculty to Courses, Courses to Exams, Courses to Assignments, Courses to Timetable, Faculty to Announcements, Courses to Announcements, and Students to Chat History. Show the many-to-many relationship between Students and Courses resolved through Student Courses. Keep the spacing neat and report-ready for a DBMS mini project."
