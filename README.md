# Official Website of D.S.G.Patil College

A complete college website built with Flask, SQLite, HTML5, CSS3, and vanilla JavaScript for academic submission.

## Folder Structure

```text
D.S.G.Patil_college_website/
├── backend/
│   ├── __init__.py
│   ├── app.py
│   ├── database.py
│   ├── models.py
│   └── routes.py
├── database/
│   ├── D.S.G.Patil_college.db
│   └── schema.sql
├── static/
│   ├── css/
│   │   └── style.css
│   ├── images/
│   │   ├── faculty/
│   │   └── gallery/
│   └── js/
│       └── script.js
├── templates/
│   ├── about.html
│   ├── admissions.html
│   ├── admin_dashboard.html
│   ├── base.html
│   ├── contact.html
│   ├── courses.html
│   ├── department_detail.html
│   ├── departments.html
│   ├── events.html
│   ├── faculty.html
│   ├── faculty_profile.html
│   ├── gallery.html
│   ├── index.html
│   ├── login.html
│   └── notices.html
└── README.md
```

## SQL Database Schema

The SQL schema is in `database/schema.sql`. The SQLite database file is created automatically the first time the Flask app starts.

## Run Project Locally

1. Create a virtual environment:

```bash
python -m venv .venv
```

2. Activate it on Windows:

```bash
.venv\Scripts\activate
```

3. Install Flask:

```bash
pip install flask
```

4. Start the project from inside `D.S.G.Patil_college_website`:

```bash
python -m backend.app
```

5. Open the website in your browser:

```text
http://127.0.0.1:5000
```

## Admin Login

- Email: `admin@D.S.G.Patilcollege.edu`
- Password: `admin123`

## Included Features

- Modern responsive homepage with hero slider and animated counters
- About, departments, department detail, courses, faculty, faculty profile, admissions, notices, events, gallery, and contact pages
- Admission enquiry form and contact form stored in SQLite
- Admin login and dashboard
- CRUD management for notices, events, gallery items, and faculty records
- Gallery lightbox, sticky navigation, smooth scrolling, reveal animations, and loading screen
