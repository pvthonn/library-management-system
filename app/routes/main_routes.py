from flask import Blueprint, render_template
from app.auth import login_required, current_user
from app.db import query_db, mark_overdue_borrows

bp = Blueprint("main", __name__)


@bp.route("/")
def index():
    return render_template("index.html")


@bp.route("/dashboard")
@login_required
def dashboard():
    mark_overdue_borrows()
    user = current_user()
    stats = {}

    if user["role"] == "student":
        stats = query_db(
            """
            SELECT
                (SELECT COUNT(*) FROM borrow_record WHERE student_id=%s AND status='借阅中') AS borrowing,
                (SELECT COUNT(*) FROM reservation WHERE student_id=%s AND status='待取书') AS reserving,
                (SELECT COUNT(*) FROM overdue_record o
                 JOIN borrow_record b ON o.record_id=b.record_id
                 WHERE b.student_id=%s AND o.status='未缴纳') AS unpaid_fines
            """,
            (user["user_id"], user["user_id"], user["user_id"]),
            one=True,
        )
    else:
        stats = query_db(
            """
            SELECT
                (SELECT COUNT(*) FROM book) AS total_books,
                (SELECT COUNT(*) FROM borrow_record WHERE status='借阅中') AS active_borrows,
                (SELECT COUNT(*) FROM reservation WHERE status='待取书') AS pending_reserves,
                (SELECT COUNT(*) FROM overdue_record WHERE status='未缴纳') AS unpaid_fines
            """,
            one=True,
        )

    return render_template("dashboard.html", stats=stats)
