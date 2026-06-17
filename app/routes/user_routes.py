from flask import Blueprint, render_template

from app.auth import login_required, role_required
from app.db import query_db

bp = Blueprint("users", __name__, url_prefix="/users")


@bp.route("/")
@login_required
@role_required("librarian")
def list_users():
    students = query_db("SELECT student_id, name, gender, department, phone, email FROM student ORDER BY student_id")
    librarians = query_db("SELECT librarian_id, name, phone, email FROM librarian ORDER BY librarian_id")
    return render_template("users/list.html", students=students, librarians=librarians)
