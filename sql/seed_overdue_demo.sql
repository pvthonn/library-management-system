USE library_db;

-- 为 PB23111575 添加一条已归还、未缴罚金的违期记录（算法导论）
INSERT INTO borrow_record (student_id, book_id, librarian_borrow_id, due_date, status)
VALUES ('PB23111575', 2, 'LIB001', DATE_ADD(CURDATE(), INTERVAL 30 DAY), '借阅中');

SET @rid = LAST_INSERT_ID();

UPDATE book SET available_copies = available_copies - 1 WHERE book_id = 2;

-- 模拟逾期归还（触发器 trg_return_after_update 会自动写入违期记录）
UPDATE borrow_record
SET due_date = DATE_SUB(CURDATE(), INTERVAL 10 DAY),
    return_date = NOW(),
    status = '已归还',
    librarian_return_id = 'LIB001'
WHERE record_id = @rid;

-- 确保罚金状态为未缴纳（演示用）
UPDATE overdue_record SET status = '未缴纳', paid_at = NULL WHERE record_id = @rid;

SELECT o.overdue_id, br.record_id, b.title, br.due_date, br.return_date,
       o.overdue_days, o.fine_amount, o.status
FROM overdue_record o
JOIN borrow_record br ON o.record_id = br.record_id
JOIN book b ON br.book_id = b.book_id
WHERE br.student_id = 'PB23111575' AND o.status = '未缴纳';
