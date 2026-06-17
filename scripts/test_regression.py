# -*- coding: utf-8 -*-
"""回归测试脚本"""
import io
import requests
import pymysql
from PIL import Image

BASE = "http://127.0.0.1:5000"
DB = dict(host="127.0.0.1", user="root", password="123456", database="library_db", charset="utf8mb4")


def db():
    return pymysql.connect(**DB, cursorclass=pymysql.cursors.DictCursor)


def main():
    passed = failed = 0

    def check(name, cond):
        nonlocal passed, failed
        if cond:
            passed += 1
            print(f"OK  {name}")
        else:
            failed += 1
            print(f"FAIL {name}")

    check("server", requests.get(BASE, timeout=3).status_code == 200)

    # 准备：学生借一本书用于还书测试
    conn = db()
    with conn.cursor() as c:
        c.execute("UPDATE book SET available_copies=total_copies WHERE book_id=5")
        c.execute("DELETE FROM overdue_record WHERE record_id IN (SELECT record_id FROM borrow_record WHERE student_id='PB23111575' AND book_id=5 AND status!='已归还')")
        c.execute("DELETE FROM borrow_record WHERE student_id='PB23111575' AND book_id=5 AND status!='已归还'")
    conn.commit()
    conn.close()

    s = requests.Session()
    s.post(BASE + "/login", data={"user_id": "PB23111575", "password": "123456", "role": "student"})
    s.post(BASE + "/borrow/student/5")
    r = s.get(BASE + "/borrow/")
    check("student borrow for return test", r.status_code == 200)

    # 设为逾期
    conn = db()
    with conn.cursor() as c:
        c.execute("UPDATE borrow_record SET due_date='2026-05-01', status='借阅中' WHERE student_id='PB23111575' AND book_id=5 AND status IN ('借阅中','已逾期')")
        c.execute("SELECT record_id FROM borrow_record WHERE student_id='PB23111575' AND book_id=5 AND status IN ('借阅中','已逾期') ORDER BY record_id DESC LIMIT 1")
        row = c.fetchone()
        rid = row["record_id"] if row else None
    conn.commit()
    conn.close()

    check("borrow record prepared", rid is not None)

    # 学生自助还书 + 缴罚金
    r = s.post(BASE + f"/borrow/{rid}/self-return", data={"pay_fine": "on"}, allow_redirects=True)
    check("student self return with pay fine", r.status_code == 200 and ("成功" in r.text or "归还" in r.text))

    conn = db()
    with conn.cursor() as c:
        c.execute("SELECT status FROM borrow_record WHERE record_id=%s", (rid,))
        br = c.fetchone()
        c.execute("SELECT status FROM overdue_record WHERE record_id=%s", (rid,))
        od = c.fetchone()
    conn.close()
    check("return status 已归还", br and br["status"] == "已归还")
    check("overdue status 已缴纳", od and od["status"] == "已缴纳")

    # 学生单独缴罚金测试：新建违期未缴记录
    conn = db()
    with conn.cursor() as c:
        c.execute(
            "INSERT INTO borrow_record (student_id,book_id,due_date,return_date,status) "
            "VALUES ('PB23111575',4,CURDATE(),NOW(),'已归还')"
        )
        rid2 = c.lastrowid
        c.execute(
            "INSERT INTO overdue_record (record_id,overdue_days,fine_amount,status) VALUES (%s,3,1.50,'未缴纳')",
            (rid2,),
        )
        oid = c.lastrowid
    conn.commit()
    conn.close()

    r = s.post(BASE + f"/overdue/{oid}/pay", allow_redirects=True)
    check("student pay overdue fine", r.status_code == 200)

    conn = db()
    with conn.cursor() as c:
        c.execute("SELECT status FROM overdue_record WHERE overdue_id=%s", (oid,))
        od2 = c.fetchone()
    conn.close()
    check("pay fine result 已缴纳", od2 and od2["status"] == "已缴纳")

    # 馆员与其他页面
    L = requests.Session()
    L.post(BASE + "/login", data={"user_id": "LIB001", "password": "123456", "role": "librarian"})
    check("users page", L.get(BASE + "/users/").status_code == 200)

    img = Image.new("RGB", (50, 50), "blue")
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    buf.seek(0)
    r = L.post(BASE + "/books/1/media", files={"cover": ("c.jpg", buf, "image/jpeg")})
    check("media upload", r.status_code == 200)

    print(f"\n合计: {passed} 通过, {failed} 失败")
    return failed == 0


if __name__ == "__main__":
    raise SystemExit(0 if main() else 1)
