from flask import Blueprint, render_template, send_from_directory, abort, current_app

from app.auth import login_required, role_required, current_user
from app.business import pay_overdue_fine as do_pay_fine
from app.db import query_db

bp = Blueprint("overdue", __name__, url_prefix="/overdue")
media_bp = Blueprint("media", __name__)


@bp.route("/")
@login_required
def list_overdue():
    user = current_user()
    sql = """
        SELECT o.*, br.student_id, br.due_date, br.return_date, b.title, s.name AS student_name
        FROM overdue_record o
        JOIN borrow_record br ON o.record_id = br.record_id
        JOIN book b ON br.book_id = b.book_id
        JOIN student s ON br.student_id = s.student_id
    """
    args = []
    if user["role"] == "student":
        sql += " WHERE br.student_id = %s"
        args.append(user["user_id"])
    sql += " ORDER BY o.created_at DESC"
    rows = query_db(sql, args)
    return render_template("overdue/list.html", records=rows)


@bp.route("/<int:overdue_id>/pay", methods=["POST"])
@login_required
def pay_fine(overdue_id):
    user = current_user()
    is_librarian = user["role"] == "librarian"
    return do_pay_fine(overdue_id, user["user_id"], is_librarian=is_librarian)


@media_bp.route("/uploads/<path:filename>")
@login_required
def serve_upload(filename):
    upload_root = current_app.config["UPLOAD_FOLDER"]
    full = upload_root / filename
    if not full.exists() or not str(full.resolve()).startswith(str(upload_root.resolve())):
        abort(404)
    return send_from_directory(upload_root, filename)
