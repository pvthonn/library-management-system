USE library_db;

DELIMITER $$

-- 触发器：借书后库存为 0 时自动取消待取书预定
DROP TRIGGER IF EXISTS trg_borrow_after_insert$$
CREATE TRIGGER trg_borrow_after_insert
AFTER INSERT ON borrow_record
FOR EACH ROW
BEGIN
    DECLARE v_available INT DEFAULT 0;
    SELECT available_copies INTO v_available FROM book WHERE book_id = NEW.book_id;

    IF v_available = 0 THEN
        UPDATE reservation
        SET status = '已取消'
        WHERE book_id = NEW.book_id AND status = '待取书';
    END IF;
END$$

-- 触发器：归还图书时恢复库存，逾期则写入违期记录
DROP TRIGGER IF EXISTS trg_return_after_update$$
CREATE TRIGGER trg_return_after_update
AFTER UPDATE ON borrow_record
FOR EACH ROW
BEGIN
    DECLARE v_fine DECIMAL(10,2) DEFAULT 0.00;
    DECLARE v_overdue_days INT DEFAULT 0;

    IF OLD.status IN ('借阅中', '已逾期') AND NEW.status = '已归还' AND NEW.return_date IS NOT NULL THEN
        UPDATE book SET available_copies = available_copies + 1 WHERE book_id = NEW.book_id;

        SET v_overdue_days = GREATEST(0, DATEDIFF(DATE(NEW.return_date), NEW.due_date));

        IF v_overdue_days > 0 THEN
            SET v_fine = fn_calc_overdue_fine(NEW.record_id);

            INSERT INTO overdue_record (record_id, overdue_days, fine_amount, status)
            VALUES (NEW.record_id, v_overdue_days, v_fine, '未缴纳')
            ON DUPLICATE KEY UPDATE
                overdue_days = v_overdue_days,
                fine_amount = v_fine,
                status = '未缴纳';
        END IF;
    END IF;
END$$

-- 触发器：每日检查将到期未还记录标记为逾期（供演示用，插入时校验）
DROP TRIGGER IF EXISTS trg_borrow_before_insert$$
CREATE TRIGGER trg_borrow_before_insert
BEFORE INSERT ON borrow_record
FOR EACH ROW
BEGIN
    IF NEW.due_date < CURDATE() THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = '应还日期不能早于今天';
    END IF;
END$$

DELIMITER ;
