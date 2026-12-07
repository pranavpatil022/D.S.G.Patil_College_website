from __future__ import annotations

from functools import wraps
from pathlib import Path
from uuid import uuid4

from flask import (
    Blueprint,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash
from werkzeug.utils import secure_filename

from .database import execute_db, query_db


main = Blueprint("main", __name__)


def admin_required(view):
    @wraps(view)
    def wrapped_view(**kwargs):
        if session.get("admin_user") is None:
            flash("Please log in to access the admin dashboard.", "warning")
            return redirect(url_for("main.login"))
        return view(**kwargs)

    return wrapped_view


def save_uploaded_file(file_storage, folder_name: str) -> str | None:
    if not file_storage or not file_storage.filename:
        return None

    filename = secure_filename(file_storage.filename)
    extension = Path(filename).suffix or ".jpg"
    generated_name = f"{uuid4().hex}{extension}"
    upload_dir = Path(current_app.static_folder) / "images" / folder_name
    upload_dir.mkdir(parents=True, exist_ok=True)
    file_storage.save(upload_dir / generated_name)
    return f"/static/images/{folder_name}/{generated_name}"


@main.app_context_processor
def inject_globals():
    departments = query_db(
        "SELECT department_id, department_name FROM departments ORDER BY department_name"
    )
    return {"nav_departments": departments}


@main.route("/")
def index():
    stats = {
        "Students": 2800,
        "Faculty": query_db("SELECT COUNT(*) AS total FROM faculty", one=True)["total"],
        "Departments": query_db("SELECT COUNT(*) AS total FROM departments", one=True)["total"],
        "Programs": query_db("SELECT COUNT(*) AS total FROM courses", one=True)["total"],
    }
    notices = query_db("SELECT * FROM notices ORDER BY date DESC LIMIT 3")
    events = query_db("SELECT * FROM events ORDER BY date ASC LIMIT 3")
    gallery_items = query_db("SELECT * FROM gallery ORDER BY image_id DESC LIMIT 6")
    departments = query_db("SELECT * FROM departments ORDER BY department_name LIMIT 6")
    highlights = [
        {"title": "NAAC-Oriented Quality Culture", "text": "Strong academic processes, outcome-based learning, and student mentoring."},
        {"title": "Career-Focused Education", "text": "Industry-aligned labs, internships, hackathons, and placement support."},
        {"title": "Vibrant Campus Life", "text": "Clubs, sports, cultural events, and community engagement throughout the year."},
    ]
    slides = gallery_items[:3]
    return render_template(
        "index.html",
        stats=stats,
        notices=notices,
        events=events,
        gallery_items=gallery_items,
        departments=departments,
        highlights=highlights,
        slides=slides,
    )


@main.route("/about")
def about():
    gallery_items = query_db("SELECT * FROM gallery ORDER BY image_id DESC LIMIT 4")
    return render_template("about.html", gallery_items=gallery_items)


@main.route("/departments")
def departments():
    items = query_db("SELECT * FROM departments ORDER BY department_name")
    return render_template("departments.html", departments=items)


@main.route("/departments/<int:department_id>")
def department_detail(department_id: int):
    department = query_db(
        "SELECT * FROM departments WHERE department_id = ?", (department_id,), one=True
    )
    if department is None:
        flash("Department not found.", "danger")
        return redirect(url_for("main.departments"))
    faculty = query_db(
        "SELECT * FROM faculty WHERE department = ? ORDER BY name",
        (department["department_name"],),
    )
    return render_template("department_detail.html", department=department, faculty=faculty)


@main.route("/courses")
def courses():
    items = query_db("SELECT * FROM courses ORDER BY level, course_name")
    ug_courses = [course for course in items if course["level"] == "Undergraduate"]
    pg_courses = [course for course in items if course["level"] == "Postgraduate"]
    return render_template("courses.html", ug_courses=ug_courses, pg_courses=pg_courses)


@main.route("/faculty")
def faculty():
    items = query_db("SELECT * FROM faculty ORDER BY name")
    return render_template("faculty.html", faculty_members=items)


@main.route("/faculty/<int:faculty_id>")
def faculty_profile(faculty_id: int):
    member = query_db("SELECT * FROM faculty WHERE faculty_id = ?", (faculty_id,), one=True)
    if member is None:
        flash("Faculty profile not found.", "danger")
        return redirect(url_for("main.faculty"))
    return render_template("faculty_profile.html", member=member)


@main.route("/admissions", methods=["GET", "POST"])
def admissions():
    courses = query_db("SELECT course_name FROM courses ORDER BY course_name")
    if request.method == "POST":
        execute_db(
            "INSERT INTO admissions (name, email, course, phone) VALUES (?, ?, ?, ?)",
            (
                request.form["name"],
                request.form["email"],
                request.form["course"],
                request.form["phone"],
            ),
        )
        flash("Admission enquiry submitted successfully.", "success")
        return redirect(url_for("main.admissions"))
    return render_template("admissions.html", courses=courses)


@main.route("/notices")
def notices():
    items = query_db("SELECT * FROM notices ORDER BY date DESC")
    return render_template("notices.html", notices=items)


@main.route("/events")
def events():
    items = query_db("SELECT * FROM events ORDER BY date ASC")
    return render_template("events.html", events=items)


@main.route("/gallery")
def gallery():
    items = query_db("SELECT * FROM gallery ORDER BY image_id DESC")
    return render_template("gallery.html", gallery_items=items)


@main.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        execute_db(
            "INSERT INTO contact_messages (name, email, message) VALUES (?, ?, ?)",
            (
                request.form["name"],
                request.form["email"],
                request.form["message"],
            ),
        )
        flash("Your message has been sent. We will get back to you soon.", "success")
        return redirect(url_for("main.contact"))
    return render_template("contact.html")


@main.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = query_db(
            "SELECT * FROM users WHERE email = ?", (request.form["email"],), one=True
        )
        if user and check_password_hash(user["password"], request.form["password"]):
            session["admin_user"] = {"id": user["id"], "name": user["name"], "role": user["role"]}
            flash("Welcome to the D.S.G.Patil College admin dashboard.", "success")
            return redirect(url_for("main.admin_dashboard"))
        flash("Invalid email or password.", "danger")
    return render_template("login.html")


@main.route("/logout")
def logout():
    session.pop("admin_user", None)
    flash("You have been logged out.", "info")
    return redirect(url_for("main.index"))


@main.route("/admin_dashboard")
@admin_required
def admin_dashboard():
    data = {
        "notices": query_db("SELECT * FROM notices ORDER BY date DESC"),
        "events": query_db("SELECT * FROM events ORDER BY date ASC"),
        "faculty_members": query_db("SELECT * FROM faculty ORDER BY name"),
        "gallery_items": query_db("SELECT * FROM gallery ORDER BY image_id DESC"),
        "messages": query_db("SELECT * FROM contact_messages ORDER BY submitted_at DESC"),
        "admissions": query_db("SELECT * FROM admissions ORDER BY submitted_at DESC"),
        "departments": query_db("SELECT department_name FROM departments ORDER BY department_name"),
    }
    return render_template("admin_dashboard.html", **data)


@main.route("/admin/notices/create", methods=["POST"])
@admin_required
def create_notice():
    execute_db(
        "INSERT INTO notices (title, description, date) VALUES (?, ?, ?)",
        (request.form["title"], request.form["description"], request.form["date"]),
    )
    flash("Notice added successfully.", "success")
    return redirect(url_for("main.admin_dashboard"))


@main.route("/admin/notices/<int:notice_id>/update", methods=["POST"])
@admin_required
def update_notice(notice_id: int):
    execute_db(
        "UPDATE notices SET title = ?, description = ?, date = ? WHERE notice_id = ?",
        (
            request.form["title"],
            request.form["description"],
            request.form["date"],
            notice_id,
        ),
    )
    flash("Notice updated successfully.", "success")
    return redirect(url_for("main.admin_dashboard"))


@main.route("/admin/notices/<int:notice_id>/delete", methods=["POST"])
@admin_required
def delete_notice(notice_id: int):
    execute_db("DELETE FROM notices WHERE notice_id = ?", (notice_id,))
    flash("Notice deleted successfully.", "info")
    return redirect(url_for("main.admin_dashboard"))


@main.route("/admin/events/create", methods=["POST"])
@admin_required
def create_event():
    image_path = save_uploaded_file(request.files.get("image"), "gallery")
    image_value = image_path or request.form.get("image_url") or "/static/images/gallery/event.svg"
    execute_db(
        "INSERT INTO events (title, description, date, image) VALUES (?, ?, ?, ?)",
        (
            request.form["title"],
            request.form["description"],
            request.form["date"],
            image_value,
        ),
    )
    flash("Event added successfully.", "success")
    return redirect(url_for("main.admin_dashboard"))


@main.route("/admin/events/<int:event_id>/update", methods=["POST"])
@admin_required
def update_event(event_id: int):
    current = query_db("SELECT * FROM events WHERE event_id = ?", (event_id,), one=True)
    image_path = save_uploaded_file(request.files.get("image"), "gallery")
    image_value = image_path or request.form.get("image_url") or current["image"]
    execute_db(
        "UPDATE events SET title = ?, description = ?, date = ?, image = ? WHERE event_id = ?",
        (
            request.form["title"],
            request.form["description"],
            request.form["date"],
            image_value,
            event_id,
        ),
    )
    flash("Event updated successfully.", "success")
    return redirect(url_for("main.admin_dashboard"))


@main.route("/admin/events/<int:event_id>/delete", methods=["POST"])
@admin_required
def delete_event(event_id: int):
    execute_db("DELETE FROM events WHERE event_id = ?", (event_id,))
    flash("Event deleted successfully.", "info")
    return redirect(url_for("main.admin_dashboard"))


@main.route("/admin/gallery/create", methods=["POST"])
@admin_required
def create_gallery_item():
    image_path = save_uploaded_file(request.files.get("image"), "gallery")
    image_value = image_path or request.form.get("image_url")
    if not image_value:
        flash("Please upload an image or provide an image URL.", "danger")
        return redirect(url_for("main.admin_dashboard"))
    execute_db(
        "INSERT INTO gallery (image_path, category, caption) VALUES (?, ?, ?)",
        (image_value, request.form["category"], request.form["caption"]),
    )
    flash("Gallery item added successfully.", "success")
    return redirect(url_for("main.admin_dashboard"))


@main.route("/admin/gallery/<int:image_id>/delete", methods=["POST"])
@admin_required
def delete_gallery_item(image_id: int):
    execute_db("DELETE FROM gallery WHERE image_id = ?", (image_id,))
    flash("Gallery item deleted successfully.", "info")
    return redirect(url_for("main.admin_dashboard"))


@main.route("/admin/faculty/create", methods=["POST"])
@admin_required
def create_faculty():
    photo_path = save_uploaded_file(request.files.get("photo"), "faculty")
    photo_value = photo_path or request.form.get("photo_url") or "/static/images/faculty/priya.svg"
    execute_db(
        """
        INSERT INTO faculty (name, department, designation, email, photo, bio)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            request.form["name"],
            request.form["department"],
            request.form["designation"],
            request.form["email"],
            photo_value,
            request.form["bio"],
        ),
    )
    flash("Faculty member added successfully.", "success")
    return redirect(url_for("main.admin_dashboard"))


@main.route("/admin/faculty/<int:faculty_id>/update", methods=["POST"])
@admin_required
def update_faculty(faculty_id: int):
    current = query_db("SELECT * FROM faculty WHERE faculty_id = ?", (faculty_id,), one=True)
    photo_path = save_uploaded_file(request.files.get("photo"), "faculty")
    photo_value = photo_path or request.form.get("photo_url") or current["photo"]
    execute_db(
        """
        UPDATE faculty
        SET name = ?, department = ?, designation = ?, email = ?, photo = ?, bio = ?
        WHERE faculty_id = ?
        """,
        (
            request.form["name"],
            request.form["department"],
            request.form["designation"],
            request.form["email"],
            photo_value,
            request.form["bio"],
            faculty_id,
        ),
    )
    flash("Faculty member updated successfully.", "success")
    return redirect(url_for("main.admin_dashboard"))


@main.route("/admin/faculty/<int:faculty_id>/delete", methods=["POST"])
@admin_required
def delete_faculty(faculty_id: int):
    execute_db("DELETE FROM faculty WHERE faculty_id = ?", (faculty_id,))
    flash("Faculty member deleted successfully.", "info")
    return redirect(url_for("main.admin_dashboard"))


