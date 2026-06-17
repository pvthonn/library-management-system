from flask import Blueprint, render_template, request, redirect, url_for, flash

from app.auth import login_required, role_required, current_user
from app.business import return_book as do_return, pay_overdue_fine as do_pay_fine
from app.db import query_db, call_procedure, mark_overdue_borrows

bp = Blueprint("borrow", __name__, url_prefix="/borrow")


@bp.route("/")
@login_required
def list_borrows():
    mark_overdue_borrows()
    user = current_user()
    if user["role"] == "student":
        records = query_db(
            """
            SELECT br.*, b.title, b.isbn, s.name AS student_name,
                   fn_calc_overdue_fine(br.record_id) AS est_fine
            FROM borrow_record br
            JOIN book b ON br.book_id = b.book_id
            JOIN student s ON br.student_id = s.student_id
            WHERE br.student_id = %s
            ORDER BY br.borrow_date DESC
            """,
            (user["user_id"],),
        )
    else:
        status = request.args.get("status", "")
        sql = """
            SELECT br.*, b.title, b.isbn, s.name AS student_name,
                   fn_calc_overdue_fine(br.record_id) AS est_fine
            FROM borrow_record br
            JOIN book b ON br.book_id = b.book_id
            JOIN student s ON br.student_id = s.student_id
            WHERE 1=1
        """
        args = []
        if status:
            sql += " AND br.status = %s"
            args.append(status)
        sql += " ORDER BY br.borrow_date DESC"
        records = query_db(sql, args)

    return render_template("borrow/list.html", records=records)


@bp.route("/create", methods=["GET", "POST"])
@role_required("librarian")
def create_borrow():
    students = query_db("SELECT student_id, name FROM student ORDER BY student_id")
    books = query_db("SELECT book_id, title, available_copies FROM book WHERE available_copies > 0 ORDER BY title")

    if request.method == "POST":
        student_id = request.form["student_id"]
        book_id = int(request.form["book_id"])
        days = int(request.form.get("days", 30))
        librarian_id = current_user()["user_id"]

        result = call_procedure("sp_borrow_book", [student_id, book_id, librarian_id, days], out_count=2)
        msg = result.get("out1", "")
        if result.get("out0"):
            flash(msg, "success")
            return redirect(url_for("borrow.list_borrows"))
        flash(msg, "danger")

    return render_template("borrow/create.html", students=students, books=books)


@bp.route("/<int:record_id>/return", methods=["POST"])
@role_required("librarian")
def return_book(record_id):
    pay_fine = request.form.get("pay_fine") == "on"
    return do_return(record_id, current_user()["user_id"], is_librarian=True, pay_fine=pay_fine)


@bp.route("/<int:record_id>/self-return", methods=["POST"])
@login_required
def student_self_return(record_id):
    user = current_user()
    if user["role"] != "student":
        flash("请由馆员办理还书", "warning")
        return redirect(url_for("borrow.list_borrows"))
    pay_fine = request.form.get("pay_fine") == "on"
    return do_return(record_id, user["user_id"], is_librarian=False, pay_fine=pay_fine)


@bp.route("/student/<int:book_id>", methods=["POST"])
@login_required
def student_borrow(book_id):
    user = current_user()
    if user["role"] != "student":
        flash("请由馆员办理借书", "warning")
        return redirect(url_for("books.book_detail", book_id=book_id))

    result = call_procedure(
        "sp_borrow_book",
        [user["user_id"], book_id, None, 30],
        out_count=2,
    )
    if result.get("out0"):
        flash(result.get("out1"), "success")
    else:
        flash(result.get("out1"), "danger")
    return redirect(url_for("books.book_detail", book_id=book_id))
