# System Architecture

## Overview

StudyGenie follows a simple three-layer architecture:

- Presentation layer: templates and static assets
- Application layer: Flask routes and chatbot logic
- Data layer: SQLite database access through a shared helper

## Mermaid Source

```mermaid
flowchart TD
    U[Student or Admin User] --> B[Browser UI]
    B --> F[Flask Application]
    F --> R[Route Handlers in app.py]
    R --> C[Chatbot Logic in chatbot.py]
    R --> D[Database Helper in database.py]
    C --> D
    D --> S[(SQLite Database)]
    R --> T[HTML Templates]
    B --> J[chat.js]
    B --> X[style.css]
```

## Component Summary

- `app.py` manages routes, authentication, dashboards, and admin APIs
- `chatbot.py` performs intent classification and database-backed response generation
- `database.py` centralizes database connection and query execution
- `schema.sql` and `seed.sql` define and populate the local database

## PNG Description

Use this description to create `docs/system_architecture.png`:

"Create a professional architecture diagram titled 'StudyGenie System Architecture'. Use a layered layout with users at the top, browser UI below, Flask application logic in the middle, and SQLite at the bottom. Inside the Flask layer, show app.py route handling, chatbot.py intent processing, and database.py query execution. Show templates, CSS, and JavaScript supporting the browser UI. Use clean boxes, arrows for data flow, and academic colors such as blue, teal, and gray. The diagram should look suitable for a GitHub README and a DBMS mini project report."
