from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from app.auth import authenticate, login_user, logout_user, login_required, current_user

bp = Blueprint("auth", __name__)


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user_id = request.form.get("user_id", "").strip()
        password = request.form.get("password", "")
        role = request.form.get("role", "student")

        user = authenticate(user_id, password, role)
        if user:
            login_user(user["user_id"], user["role"], user["name"])
            flash(f"欢迎，{user['name']}！", "success")
            next_url = request.args.get("next") or url_for("main.dashboard")
            return redirect(next_url)
        flash("账号或密码错误", "danger")

    return render_template("login.html")


@bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("已退出登录", "info")
    return redirect(url_for("auth.login"))
