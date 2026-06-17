from flask import flash, redirect, url_for

from app.db import call_procedure


def return_book(record_id, operator_id, is_librarian, pay_fine, redirect_endpoint="borrow.list_borrows"):
    result = call_procedure(
        "sp_return_book",
        [record_id, operator_id, 1 if is_librarian else 0, 1 if pay_fine else 0],
        out_count=1,
    )
    msg = result.get("out0", "操作完成")
    if "失败" in msg or "已归还" in msg and "成功" not in msg:
        flash(msg, "warning" if "已归还" in msg else "danger")
    else:
        flash(msg, "success")
    return redirect(url_for(redirect_endpoint))


def pay_overdue_fine(overdue_id, operator_id, is_librarian, redirect_endpoint="overdue.list_overdue"):
    result = call_procedure(
        "sp_pay_overdue_fine",
        [overdue_id, operator_id, 1 if is_librarian else 0],
        out_count=1,
    )
    msg = result.get("out0", "操作完成")
    if "失败" in msg or "重复" in msg:
        flash(msg, "warning" if "重复" in msg else "danger")
    else:
        flash(msg, "success")
    return redirect(url_for(redirect_endpoint))
