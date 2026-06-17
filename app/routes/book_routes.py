import os
import uuid
from pathlib import Path

from flask import (
    Blueprint, render_template, request, redirect, url_for, flash, current_app
)

from app.auth import login_required, role_required, current_user
from app.db import query_db, execute_db, get_db, call_procedure
from app.book_queries import BOOK_INVENTORY_FIELDS

bp = Blueprint("books", __name__, url_prefix="/books")


def _allowed_file(filename, media_type):
    ext = Path(filename).suffix.lower()
    cfg = current_app.config
    if media_type == "image":
        return ext in cfg["ALLOWED_IMAGE_EXT"]
    if media_type == "video":
        return ext in cfg["ALLOWED_VIDEO_EXT"]
    return ext in cfg["ALLOWED_FILE_EXT"]


def _save_upload(file_storage, media_type):
    if not file_storage or not file_storage.filename:
        return None, None

    if not _allowed_file(file_storage.filename, media_type):
        raise ValueError(f"不支持的{media_type}文件格式")

    ext = Path(file_storage.filename).suffix.lower()
    subdir = {"image": "images", "video": "videos", "file": "files"}[media_type]
    save_dir = current_app.config["UPLOAD_FOLDER"] / subdir
    save_dir.mkdir(parents=True, exist_ok=True)

    new_name = f"{uuid.uuid4().hex}{ext}"
    save_path = save_dir / new_name
    file_storage.save(save_path)
    rel_path = f"{subdir}/{new_name}"
    return rel_path, file_storage.filename


@bp.route("/")
@login_required
def list_books():
    keyword = request.args.get("q", "").strip()
    category_id = request.args.get("category_id", "")

    sql = f"""
        SELECT b.*, c.category_name, {BOOK_INVENTORY_FIELDS}
        FROM book b
        JOIN book_category c ON b.category_id = c.category_id
        WHERE 1=1
    """
    args = []
    if keyword:
        sql += " AND (b.title LIKE %s OR b.author LIKE %s OR b.isbn LIKE %s)"
        like = f"%{keyword}%"
        args.extend([like, like, like])
    if category_id:
        sql += " AND b.category_id = %s"
        args.append(category_id)
    sql += " ORDER BY b.book_id DESC"

    books = query_db(sql, args)
    categories = query_db("SELECT * FROM book_category ORDER BY category_id")
    return render_template("books/list.html", books=books, categories=categories, keyword=keyword, category_id=category_id)


@bp.route("/<int:book_id>")
@login_required
def book_detail(book_id):
    user = current_user()
    book = query_db(
        f"""
        SELECT b.*, c.category_name, {BOOK_INVENTORY_FIELDS}
        FROM book b JOIN book_category c ON b.category_id = c.category_id
        WHERE b.book_id = %s
        """,
        (book_id,),
        one=True,
    )
    if not book:
        flash("图书不存在", "warning")
        return redirect(url_for("books.list_books"))

    my_reservation = None
    if user["role"] == "student":
        my_reservation = query_db(
            """
            SELECT reservation_id, expire_date FROM reservation
            WHERE student_id = %s AND book_id = %s AND status = '待取书'
            LIMIT 1
            """,
            (user["user_id"], book_id),
            one=True,
        )

    media = query_db(
        "SELECT * FROM media_asset WHERE ref_type='book' AND ref_id=%s ORDER BY upload_time DESC",
        (str(book_id),),
    )
    return render_template("books/detail.html", book=book, media=media, my_reservation=my_reservation)


@bp.route("/create", methods=["GET", "POST"])
@role_required("librarian")
def create_book():
    categories = query_db("SELECT * FROM book_category ORDER BY category_id")
    if request.method == "POST":
        conn = get_db()
        try:
            conn.begin()
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO book (isbn, title, author, publisher, publish_date, category_id, description, total_copies, available_copies)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        request.form["isbn"].strip(),
                        request.form["title"].strip(),
                        request.form["author"].strip(),
                        request.form.get("publisher", "").strip() or None,
                        request.form.get("publish_date") or None,
                        int(request.form["category_id"]),
                        request.form.get("description", "").strip(),
                        int(request.form.get("total_copies", 1)),
                        int(request.form.get("total_copies", 1)),
                    ),
                )
                book_id = cur.lastrowid
                user = current_user()
                updates = {}
                for field, mtype, col in [
                    ("cover", "image", "cover_image_path"),
                    ("video", "video", "intro_video_path"),
                    ("ebook", "file", "ebook_file_path"),
                ]:
                    f = request.files.get(field)
                    if f and f.filename:
                        rel_path, orig_name = _save_upload(f, mtype)
                        updates[col] = rel_path
                        cur.execute(
                            """
                            INSERT INTO media_asset (ref_type, ref_id, media_type, file_name, file_path, file_size, uploader_id)
                            VALUES ('book', %s, %s, %s, %s, %s, %s)
                            """,
                            (str(book_id), mtype, orig_name, rel_path, os.path.getsize(current_app.config["UPLOAD_FOLDER"] / rel_path), user["user_id"]),
                        )
                if updates:
                    sets = ", ".join([f"{k}=%s" for k in updates])
                    cur.execute(f"UPDATE book SET {sets} WHERE book_id=%s", list(updates.values()) + [book_id])
            conn.commit()
            flash("图书添加成功", "success")
            return redirect(url_for("books.book_detail", book_id=book_id))
        except Exception as e:
            conn.rollback()
            err = str(e)
            if "Duplicate entry" in err and "isbn" in err:
                flash("添加失败：ISBN 已存在", "danger")
            else:
                flash(f"添加失败：{e}", "danger")

    return render_template("books/form.html", book=None, categories=categories)


@bp.route("/<int:book_id>/edit", methods=["GET", "POST"])
@role_required("librarian")
def edit_book(book_id):
    book = query_db("SELECT * FROM book WHERE book_id=%s", (book_id,), one=True)
    if not book:
        flash("图书不存在", "warning")
        return redirect(url_for("books.list_books"))

    categories = query_db("SELECT * FROM book_category ORDER BY category_id")
    if request.method == "POST":
        total = int(request.form.get("total_copies", book["total_copies"]))
        borrowed = book["total_copies"] - book["available_copies"]
        available = max(0, total - borrowed)
        execute_db(
            """
            UPDATE book SET isbn=%s, title=%s, author=%s, publisher=%s, publish_date=%s,
            category_id=%s, description=%s, total_copies=%s, available_copies=%s
            WHERE book_id=%s
            """,
            (
                request.form["isbn"].strip(),
                request.form["title"].strip(),
                request.form["author"].strip(),
                request.form.get("publisher", "").strip() or None,
                request.form.get("publish_date") or None,
                int(request.form["category_id"]),
                request.form.get("description", "").strip(),
                total,
                available,
                book_id,
            ),
        )
        flash("图书信息已更新", "success")
        return redirect(url_for("books.book_detail", book_id=book_id))

    return render_template("books/form.html", book=book, categories=categories)


@bp.route("/<int:book_id>/media", methods=["POST"])
@role_required("librarian")
def upload_media(book_id):
    book = query_db("SELECT book_id FROM book WHERE book_id=%s", (book_id,), one=True)
    if not book:
        flash("图书不存在", "warning")
        return redirect(url_for("books.list_books"))

    user = current_user()
    col_map = {"cover": ("image", "cover_image_path"), "video": ("video", "intro_video_path"), "ebook": ("file", "ebook_file_path")}

    try:
        for field, (mtype, col) in col_map.items():
            f = request.files.get(field)
            if f and f.filename:
                rel_path, orig_name = _save_upload(f, mtype)
                execute_db(f"UPDATE book SET {col}=%s WHERE book_id=%s", (rel_path, book_id))
                execute_db(
                    """
                    INSERT INTO media_asset (ref_type, ref_id, media_type, file_name, file_path, file_size, uploader_id)
                    VALUES ('book', %s, %s, %s, %s, %s, %s)
                    """,
                    (str(book_id), mtype, orig_name, rel_path, os.path.getsize(current_app.config["UPLOAD_FOLDER"] / rel_path), user["user_id"]),
                )
        flash("媒体文件上传成功", "success")
    except Exception as e:
        flash(f"上传失败：{e}", "danger")

    return redirect(url_for("books.book_detail", book_id=book_id))


@bp.route("/<int:book_id>/delete", methods=["POST"])
@role_required("librarian")
def delete_book(book_id):
    active = query_db(
        "SELECT COUNT(*) AS cnt FROM borrow_record WHERE book_id=%s AND status IN ('借阅中','已逾期')",
        (book_id,),
        one=True,
    )
    if active and active["cnt"] > 0:
        flash("删除失败：该书仍有未归还的借阅记录", "danger")
        return redirect(url_for("books.book_detail", book_id=book_id))

    execute_db("DELETE FROM reservation WHERE book_id=%s", (book_id,))
    execute_db("DELETE FROM media_asset WHERE ref_type='book' AND ref_id=%s", (str(book_id),))
    execute_db("DELETE FROM book WHERE book_id=%s", (book_id,))
    flash("图书已删除", "success")
    return redirect(url_for("books.list_books"))
