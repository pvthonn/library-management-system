from functools import wraps
from flask import session, redirect, url_for, flash, request
from werkzeug.security import check_password_hash

from app.db import query_db


def login_user(user_id, role, name):
    session["user_id"] = user_id
    session["role"] = role
    session["name"] = name


def logout_user():
    session.clear()


def current_user():
    if "user_id" not in session:
        return None
    return {
        "user_id": session["user_id"],
        "role": session["role"],
        "name": session.get("name", ""),
    }


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            flash("请先登录", "warning")
            return redirect(url_for("auth.login", next=request.path))
        return view(*args, **kwargs)

    return wrapped


def role_required(*roles):
    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if "user_id" not in session:
                flash("请先登录", "warning")
                return redirect(url_for("auth.login"))
            if session.get("role") not in roles:
                flash("权限不足", "danger")
                return redirect(url_for("main.dashboard"))
            return view(*args, **kwargs)

        return wrapped

    return decorator


def authenticate(user_id, password, role):
    if role == "student":
        row = query_db(
            "SELECT student_id AS uid, name, password_hash FROM student WHERE student_id = %s",
            (user_id,),
            one=True,
        )
    else:
        row = query_db(
            "SELECT librarian_id AS uid, name, password_hash FROM librarian WHERE librarian_id = %s",
            (user_id,),
            one=True,
        )
    if row and check_password_hash(row["password_hash"], password):
        return {"user_id": row["uid"], "name": row["name"], "role": role}
    return None
