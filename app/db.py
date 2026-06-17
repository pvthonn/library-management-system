import pymysql
from flask import g, current_app


def get_db():
    if "db_conn" not in g:
        g.db_conn = pymysql.connect(
            host=current_app.config["MYSQL_HOST"],
            port=current_app.config["MYSQL_PORT"],
            user=current_app.config["MYSQL_USER"],
            password=current_app.config["MYSQL_PASSWORD"],
            database=current_app.config["MYSQL_DATABASE"],
            charset="utf8mb4",
            cursorclass=pymysql.cursors.DictCursor,
            autocommit=False,
        )
    return g.db_conn


def close_db(_=None):
    conn = g.pop("db_conn", None)
    if conn is not None:
        conn.close()


def query_db(sql, args=None, one=False):
    conn = get_db()
    with conn.cursor() as cur:
        cur.execute(sql, args or ())
        rows = cur.fetchall()
    return (rows[0] if rows else None) if one else rows


def execute_db(sql, args=None):
    conn = get_db()
    with conn.cursor() as cur:
        cur.execute(sql, args or ())
        last_id = cur.lastrowid
    conn.commit()
    return last_id


def call_procedure(proc_name, in_args, out_count=2):
    conn = get_db()
    placeholders = ", ".join(["%s"] * len(in_args))
    out_vars = ", ".join([f"@out{i}" for i in range(out_count)])
    call_sql = f"CALL {proc_name}({placeholders}, {out_vars})"
    with conn.cursor() as cur:
        cur.execute(call_sql, in_args)
        # MySQL CALL 可能返回多个结果集，需全部消费
        while cur.nextset():
            pass
        cur.execute("SELECT " + ", ".join([f"@out{i} AS out{i}" for i in range(out_count)]))
        result = cur.fetchone()
    conn.commit()
    return result


def mark_overdue_borrows():
    """将已过应还日期但未归还的记录标记为已逾期"""
    conn = get_db()
    with conn.cursor() as cur:
        cur.execute(
            """
            UPDATE borrow_record
            SET status = '已逾期'
            WHERE status = '借阅中' AND due_date < CURDATE()
            """
        )
    conn.commit()
