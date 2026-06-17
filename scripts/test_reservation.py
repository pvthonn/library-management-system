# -*- coding: utf-8 -*-
import requests
import pymysql

BASE = "http://127.0.0.1:5000"
conn = pymysql.connect(
    host="127.0.0.1", user="root", password="123456", database="library_db",
    charset="utf8mb4", cursorclass=pymysql.cursors.DictCursor,
)
with conn.cursor() as c:
    c.execute("UPDATE book SET available_copies=total_copies WHERE book_id=3")
    c.execute("DELETE FROM reservation WHERE book_id=3 AND status='待取书'")
    c.execute("SELECT available_copies, total_copies FROM book WHERE book_id=3")
    before = c.fetchone()
conn.commit()

s = requests.Session()
s.post(BASE + "/login", data={"user_id": "PB23111575", "password": "123456", "role": "student"})

r = s.get(BASE + "/books/3")
assert r.status_code == 200
print("before reserve - detail ok")

s.post(BASE + "/reservations/3", data={"days": 7})

with conn.cursor() as c:
    c.execute(
        "SELECT available_copies, "
        "(SELECT COUNT(*) FROM reservation WHERE book_id=3 AND status='待取书') AS pending "
        "FROM book WHERE book_id=3"
    )
    after = c.fetchone()
conn.close()

r = s.get(BASE + "/books/3")
text = r.text
expected_effective = max(0, after["available_copies"] - after["pending"])
print(f"available={after['available_copies']}, pending={after['pending']}, effective={expected_effective}")
assert str(expected_effective) in text, f"effective {expected_effective} not in page"
print("effective available display OK")

r = s.get(BASE + "/reservations/")
assert "取书" in r.text
print("pickup button OK")

conn = pymysql.connect(
    host="127.0.0.1", user="root", password="123456", database="library_db",
    charset="utf8mb4", cursorclass=pymysql.cursors.DictCursor,
)
with conn.cursor() as c:
    c.execute(
        "SELECT reservation_id FROM reservation WHERE student_id='PB23111575' "
        "AND book_id=3 AND status='待取书' LIMIT 1"
    )
    row = c.fetchone()
conn.close()

r = s.post(BASE + f"/reservations/{row['reservation_id']}/pickup", allow_redirects=True)
assert r.status_code == 200
print("pickup flow OK")

print("ALL TESTS PASSED")
