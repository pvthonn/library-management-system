from flask import Blueprint, render_template, request, redirect, url_for, flash

from app.auth import login_required, current_user
from app.db import query_db, execute_db, call_procedure

bp = Blueprint("reserve", __name__, url_prefix="/reservations")


@bp.route("/")
@login_required
def list_reservations():
    user = current_user()
    if user["role"] == "student":
        rows = query_db(
            """
            SELECT r.*, b.title, b.isbn, b.book_id, b.available_copies
            FROM reservation r JOIN book b ON r.book_id = b.book_id
            WHERE r.student_id = %s ORDER BY r.reserve_date DESC
            """,
            (user["user_id"],),
        )
    else:
        rows = query_db(
            """
            SELECT r.*, b.title, b.isbn, b.book_id, b.available_copies, s.name AS student_name
            FROM reservation r
            JOIN book b ON r.book_id = b.book_id
            JOIN student s ON r.student_id = s.student_id
            ORDER BY r.reserve_date DESC
            """
        )
    return render_template("reserve/list.html", reservations=rows)


@bp.route("/<int:book_id>", methods=["POST"])
@login_required
def reserve_book(book_id):
    user = current_user()
    if user["role"] != "student":
        flash("仅学生可预定图书", "warning")
        return redirect(url_for("books.book_detail", book_id=book_id))

    days = int(request.form.get("days", 7))
    result = call_procedure("sp_reserve_book", [user["user_id"], book_id, days], out_count=2)
    if result.get("out0"):
        flash(result.get("out1"), "success")
    else:
        flash(result.get("out1"), "danger")
    return redirect(url_for("books.book_detail", book_id=book_id))


@bp.route("/<int:reservation_id>/pickup", methods=["POST"])
@login_required
def pickup_reservation(reservation_id):
    user = current_user()
    is_librarian = user["role"] == "librarian"
    days = int(request.form.get("days", 30))

    result = call_procedure(
        "sp_fulfill_reservation",
        [reservation_id, user["user_id"], 1 if is_librarian else 0, days],
        out_count=2,
    )
    msg = result.get("out1", "")
    if result.get("out0"):
        flash(msg, "success")
        return redirect(url_for("borrow.list_borrows"))
    flash(msg, "danger")
    return redirect(url_for("reserve.list_reservations"))


@bp.route("/<int:reservation_id>/cancel", methods=["POST"])
@login_required
def cancel_reservation(reservation_id):
    user = current_user()
    row = query_db("SELECT * FROM reservation WHERE reservation_id=%s", (reservation_id,), one=True)
    if not row:
        flash("预定记录不存在", "warning")
        return redirect(url_for("reserve.list_reservations"))

    if user["role"] == "student" and row["student_id"] != user["user_id"]:
        flash("无权取消此预定", "danger")
        return redirect(url_for("reserve.list_reservations"))

    execute_db("UPDATE reservation SET status='已取消' WHERE reservation_id=%s", (reservation_id,))
    flash("预定已取消", "success")
    return redirect(url_for("reserve.list_reservations"))
