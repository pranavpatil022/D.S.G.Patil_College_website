from __future__ import annotations

import sqlite3
from pathlib import Path

from flask import current_app, g
from werkzeug.security import generate_password_hash


BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_DIR = BASE_DIR / "database"
DATABASE_PATH = DATABASE_DIR / "D.S.G.Patil_college.db"
SCHEMA_PATH = DATABASE_DIR / "schema.sql"


def get_db() -> sqlite3.Connection:
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
    return g.db


def close_db(_error=None) -> None:
    db = g.pop("db", None)
    if db is not None:
        db.close()


def query_db(query: str, args: tuple = (), one: bool = False):
    cur = get_db().execute(query, args)
    rows = cur.fetchall()
    cur.close()
    return (rows[0] if rows else None) if one else rows


def execute_db(query: str, args: tuple = ()) -> int:
    db = get_db()
    cur = db.execute(query, args)
    db.commit()
    lastrowid = cur.lastrowid
    cur.close()
    return lastrowid


def init_db() -> None:
    db = sqlite3.connect(DATABASE_PATH)
    with open(SCHEMA_PATH, "r", encoding="utf-8") as schema_file:
        db.executescript(schema_file.read())

    db.execute(
        "INSERT INTO users (name, email, password, role) VALUES (?, ?, ?, ?)",
        ("Administrator", "admin@D.S.G.Patilcollege.edu", generate_password_hash("admin123"), "admin"),
    )

    departments = [
        (
            "Computer Science Department",
            "The Computer Science Department at D.S.G.Patil College prepares students for modern software, AI, and cloud careers through project-based learning and industry collaboration.",
            "Dr. Priya D.S.G.Patil",
            "Advanced programming lab, AI and data science lab, innovation studio, and cloud computing center.",
            "/static/images/gallery/lab.svg",
        ),
        (
            "Mechanical Engineering Department",
            "Students gain strong foundations in design, manufacturing, thermal systems, and robotics supported by practical workshops and simulation tools.",
            "Dr. Vivek Sharma",
            "CAD/CAM lab, thermal engineering lab, manufacturing workshop, and robotics prototyping cell.",
            "/static/images/gallery/classroom.svg",
        ),
        (
            "Civil Engineering Department",
            "The department develops future civil engineers with hands-on exposure to structures, surveying, construction planning, and sustainable urban design.",
            "Prof. Anjali Rao",
            "Survey lab, concrete technology lab, geotechnical lab, and environmental engineering lab.",
            "/static/images/gallery/campus.svg",
        ),
        (
            "Electrical Engineering Department",
            "D.S.G.Patil College trains electrical engineers in power systems, embedded controls, renewable energy, and industrial automation.",
            "Dr. Kiran Patel",
            "Machines lab, power systems lab, embedded systems lab, and solar energy testing center.",
            "/static/images/gallery/activities.svg",
        ),
        (
            "Commerce Department",
            "The Commerce Department blends business analytics, finance, taxation, and entrepreneurship to build career-ready graduates.",
            "Prof. Sneha Menon",
            "Business simulation lab, commerce analytics lab, and entrepreneurship incubation hub.",
            "/static/images/gallery/event.svg",
        ),
        (
            "Arts Department",
            "The Arts Department encourages creative expression, critical thinking, and communication through humanities and liberal education.",
            "Dr. Meera Iyer",
            "Media studio, language lab, seminar halls, and performing arts practice spaces.",
            "/static/images/gallery/green-campus.svg",
        ),
    ]
    db.executemany(
        """
        INSERT INTO departments (department_name, description, hod_name, facilities, image_path)
        VALUES (?, ?, ?, ?, ?)
        """,
        departments,
    )

    faculty_rows = [
        ("Dr. Priya D.S.G.Patil", "Computer Science Department", "Professor & HOD", "priya.D.S.G.Patil@D.S.G.Patilcollege.edu", "/static/images/faculty/priya.svg", "Researcher in AI systems and academic innovation."),
        ("Prof. Arjun Verma", "Computer Science Department", "Associate Professor", "arjun.verma@D.S.G.Patilcollege.edu", "/static/images/faculty/arjun.svg", "Specialist in full-stack development and cloud architecture."),
        ("Dr. Vivek Sharma", "Mechanical Engineering Department", "Professor & HOD", "vivek.sharma@D.S.G.Patilcollege.edu", "/static/images/faculty/vivek.svg", "Focuses on smart manufacturing and mechatronics."),
        ("Prof. Anjali Rao", "Civil Engineering Department", "Professor & HOD", "anjali.rao@D.S.G.Patilcollege.edu", "/static/images/faculty/anjali.svg", "Works on sustainable structures and urban resilience."),
        ("Dr. Kiran Patel", "Electrical Engineering Department", "Professor & HOD", "kiran.patel@D.S.G.Patilcollege.edu", "/static/images/faculty/kiran.svg", "Leads research in renewable power systems and automation."),
        ("Prof. Sneha Menon", "Commerce Department", "Professor & HOD", "sneha.menon@D.S.G.Patilcollege.edu", "/static/images/faculty/sneha.svg", "Guides finance, taxation, and startup mentorship."),
        ("Dr. Meera Iyer", "Arts Department", "Professor & HOD", "meera.iyer@D.S.G.Patilcollege.edu", "/static/images/faculty/meera.svg", "Teaches media studies and critical communication."),
    ]
    db.executemany(
        """
        INSERT INTO faculty (name, department, designation, email, photo, bio)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        faculty_rows,
    )

    course_rows = [
        ("B.Tech", "Undergraduate", "4 Years", "A professional engineering degree with specializations aligned to modern industry needs.", "10+2 with Mathematics, Physics, and qualifying entrance score.", "Software engineering, core engineering roles, analytics, research, and entrepreneurship."),
        ("B.Sc", "Undergraduate", "3 Years", "A science-focused program designed for analytical thinking and applied laboratory work.", "10+2 in science stream from a recognized board.", "Research assistant, lab technologist, data analyst, teacher, and higher studies."),
        ("B.Com", "Undergraduate", "3 Years", "A commerce and business foundations program covering finance, accounting, and management.", "10+2 in any stream with preference for commerce background.", "Accounting, banking, finance operations, auditing, and business administration."),
        ("M.Tech", "Postgraduate", "2 Years", "An advanced engineering program emphasizing research, specialization, and innovation.", "Relevant bachelor's degree in engineering or technology.", "R&D engineer, specialist consultant, academic careers, and leadership roles."),
        ("MBA", "Postgraduate", "2 Years", "A management program focused on leadership, strategy, analytics, and business growth.", "Bachelor's degree with qualifying management entrance score.", "Marketing, HR, finance, operations, consulting, and entrepreneurship."),
        ("MCA", "Postgraduate", "2 Years", "An advanced computing program centered on software systems, applications, and digital transformation.", "Bachelor's degree with mathematics background.", "Software architect, system analyst, developer, and IT project lead."),
    ]
    db.executemany(
        """
        INSERT INTO courses (course_name, level, duration, description, eligibility, careers)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        course_rows,
    )

    notice_rows = [
        ("Mid-Semester Examination Schedule", "The mid-semester examination timetable for all UG and PG programs has been published. Students should download the schedule from the academic office.", "2026-03-05"),
        ("Admissions Open for 2026 Intake", "Online admissions are now open for undergraduate and postgraduate programs at D.S.G.Patil College.", "2026-03-01"),
        ("Holiday Notice for Ugadi", "The college campus will remain closed on March 20, 2026, on account of Ugadi celebrations.", "2026-03-08"),
    ]
    db.executemany("INSERT INTO notices (title, description, date) VALUES (?, ?, ?)", notice_rows)

    event_rows = [
        ("National AI Seminar", "Industry experts and faculty will discuss AI in education, healthcare, and smart manufacturing.", "2026-03-18", "/static/images/gallery/event.svg"),
        ("Annual Sports Meet", "A vibrant campus-wide sports event featuring athletics, indoor games, and team competitions.", "2026-03-22", "/static/images/gallery/activities.svg"),
        ("Entrepreneurship Workshop", "Startup founders will mentor students on ideation, pitching, and business planning.", "2026-03-28", "/static/images/gallery/classroom.svg"),
    ]
    db.executemany("INSERT INTO events (title, description, date, image) VALUES (?, ?, ?, ?)", event_rows)

    gallery_rows = [
        ("/static/images/gallery/campus.svg", "Campus", "Main academic block"),
        ("/static/images/gallery/classroom.svg", "Classrooms", "Smart classroom experience"),
        ("/static/images/gallery/lab.svg", "Laboratories", "Hands-on practical learning"),
        ("/static/images/gallery/event.svg", "Events", "Student innovation showcase"),
        ("/static/images/gallery/activities.svg", "Student Activities", "Clubs, leadership, and campus life"),
        ("/static/images/gallery/green-campus.svg", "Campus", "Lush green learning spaces"),
    ]
    db.executemany("INSERT INTO gallery (image_path, category, caption) VALUES (?, ?, ?)", gallery_rows)

    db.commit()
    db.close()


def init_app(app) -> None:
    DATABASE_DIR.mkdir(parents=True, exist_ok=True)
    app.teardown_appcontext(close_db)
    if not DATABASE_PATH.exists():
        init_db()

