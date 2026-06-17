# 图书库存相关 SQL 片段（可借数 = 实际可借 - 待取预定数）

BOOK_INVENTORY_FIELDS = """
    (SELECT COUNT(*) FROM reservation r
     WHERE r.book_id = b.book_id AND r.status = '待取书') AS pending_reservations,
    GREATEST(0, b.available_copies - (SELECT COUNT(*) FROM reservation r
     WHERE r.book_id = b.book_id AND r.status = '待取书')) AS effective_available
"""
