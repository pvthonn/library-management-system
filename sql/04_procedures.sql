USE library_db;

DELIMITER $$

-- 存储过程：办理借书（含事务）
DROP PROCEDURE IF EXISTS sp_borrow_book$$
CREATE PROCEDURE sp_borrow_book(
    IN p_student_id VARCHAR(20),
    IN p_book_id INT,
    IN p_librarian_id VARCHAR(20),
    IN p_days INT,
    OUT p_record_id INT,
    OUT p_result_msg VARCHAR(200)
)
BEGIN
    DECLARE v_available INT DEFAULT 0;
    DECLARE v_borrowing INT DEFAULT 0;
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        SET p_record_id = 0;
        SET p_result_msg = '借书失败：数据库异常，事务已回滚';
    END;

    START TRANSACTION;

    SELECT available_copies INTO v_available FROM book WHERE book_id = p_book_id FOR UPDATE;

    IF v_available IS NULL THEN
        ROLLBACK;
        SET p_record_id = 0;
        SET p_result_msg = '借书失败：图书不存在';
    ELSEIF v_available <= 0 THEN
        ROLLBACK;
        SET p_record_id = 0;
        SET p_result_msg = '借书失败：库存不足';
    ELSE
        SELECT COUNT(*) INTO v_borrowing
        FROM borrow_record
        WHERE student_id = p_student_id AND book_id = p_book_id AND status IN ('借阅中', '已逾期');

        IF v_borrowing > 0 THEN
            ROLLBACK;
            SET p_record_id = 0;
            SET p_result_msg = '借书失败：该生已借阅此书且未归还';
        ELSE
            INSERT INTO borrow_record (student_id, book_id, librarian_borrow_id, due_date, status)
            VALUES (p_student_id, p_book_id, p_librarian_id, DATE_ADD(CURDATE(), INTERVAL p_days DAY), '借阅中');

            SET p_record_id = LAST_INSERT_ID();

            UPDATE book SET available_copies = available_copies - 1 WHERE book_id = p_book_id;

            COMMIT;
            SET p_result_msg = CONCAT('借书成功，记录编号：', p_record_id);
        END IF;
    END IF;
END$$

-- 存储过程：学生预定图书
DROP PROCEDURE IF EXISTS sp_reserve_book$$
CREATE PROCEDURE sp_reserve_book(
    IN p_student_id VARCHAR(20),
    IN p_book_id INT,
    IN p_days INT,
    OUT p_reservation_id INT,
    OUT p_result_msg VARCHAR(200)
)
BEGIN
    DECLARE v_pending INT DEFAULT 0;

    SELECT COUNT(*) INTO v_pending
    FROM reservation
    WHERE student_id = p_student_id AND book_id = p_book_id AND status = '待取书';

    IF v_pending > 0 THEN
        SET p_reservation_id = 0;
        SET p_result_msg = '预定失败：已有待取书的预定记录';
    ELSE
        INSERT INTO reservation (student_id, book_id, expire_date, status)
        VALUES (p_student_id, p_book_id, DATE_ADD(CURDATE(), INTERVAL p_days DAY), '待取书');

        SET p_reservation_id = LAST_INSERT_ID();
        SET p_result_msg = CONCAT('预定成功，预定编号：', p_reservation_id);
    END IF;
END$$

-- 存储过程：归还图书（馆员办理 / 学生自助还书，含可选缴罚金）
DROP PROCEDURE IF EXISTS sp_return_book$$
CREATE PROCEDURE sp_return_book(
    IN p_record_id INT,
    IN p_operator_id VARCHAR(20),
    IN p_is_librarian TINYINT,
    IN p_pay_fine TINYINT,
    OUT p_result_msg VARCHAR(200)
)
BEGIN
    DECLARE v_student_id VARCHAR(20);
    DECLARE v_status VARCHAR(10);
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        SET p_result_msg = '归还失败：数据库异常，事务已回滚';
    END;

    START TRANSACTION;

    SELECT student_id, status INTO v_student_id, v_status
    FROM borrow_record WHERE record_id = p_record_id FOR UPDATE;

    IF v_status IS NULL THEN
        ROLLBACK;
        SET p_result_msg = '归还失败：借阅记录不存在';
    ELSEIF v_status = '已归还' THEN
        ROLLBACK;
        SET p_result_msg = '该图书已归还';
    ELSEIF p_is_librarian = 0 AND v_student_id <> p_operator_id THEN
        ROLLBACK;
        SET p_result_msg = '归还失败：只能归还本人借阅的图书';
    ELSE
        UPDATE borrow_record
        SET return_date = NOW(),
            status = '已归还',
            librarian_return_id = IF(p_is_librarian = 1, p_operator_id, NULL)
        WHERE record_id = p_record_id;

        IF p_pay_fine = 1 THEN
            UPDATE overdue_record
            SET status = '已缴纳', paid_at = NOW()
            WHERE record_id = p_record_id AND status = '未缴纳';
        END IF;

        COMMIT;
        IF p_pay_fine = 1 THEN
            SET p_result_msg = '归还成功，违期罚金已一并缴纳';
        ELSE
            SET p_result_msg = '归还成功';
        END IF;
    END IF;
END$$

-- 存储过程：缴纳违期罚金（学生自助 / 馆员代收）
DROP PROCEDURE IF EXISTS sp_pay_overdue_fine$$
CREATE PROCEDURE sp_pay_overdue_fine(
    IN p_overdue_id INT,
    IN p_operator_id VARCHAR(20),
    IN p_is_librarian TINYINT,
    OUT p_result_msg VARCHAR(200)
)
BEGIN
    DECLARE v_student_id VARCHAR(20);
    DECLARE v_status VARCHAR(10);
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        SET p_result_msg = '缴纳失败：数据库异常，事务已回滚';
    END;

    START TRANSACTION;

    SELECT br.student_id, o.status INTO v_student_id, v_status
    FROM overdue_record o
    JOIN borrow_record br ON o.record_id = br.record_id
    WHERE o.overdue_id = p_overdue_id FOR UPDATE;

    IF v_status IS NULL THEN
        ROLLBACK;
        SET p_result_msg = '缴纳失败：违期记录不存在';
    ELSEIF v_status = '已缴纳' THEN
        ROLLBACK;
        SET p_result_msg = '罚金已缴纳，请勿重复操作';
    ELSEIF p_is_librarian = 0 AND v_student_id <> p_operator_id THEN
        ROLLBACK;
        SET p_result_msg = '缴纳失败：只能缴纳本人的违期罚金';
    ELSE
        UPDATE overdue_record SET status = '已缴纳', paid_at = NOW() WHERE overdue_id = p_overdue_id;
        COMMIT;
        SET p_result_msg = '违期罚金缴纳成功';
    END IF;
END$$

-- 存储过程：预定取书（学生自助 / 馆员确认，事务内完成借出并更新预定状态）
DROP PROCEDURE IF EXISTS sp_fulfill_reservation$$
CREATE PROCEDURE sp_fulfill_reservation(
    IN p_reservation_id INT,
    IN p_operator_id VARCHAR(20),
    IN p_is_librarian TINYINT,
    IN p_borrow_days INT,
    OUT p_record_id INT,
    OUT p_result_msg VARCHAR(200)
)
BEGIN
    DECLARE v_student_id VARCHAR(20);
    DECLARE v_book_id INT;
    DECLARE v_status VARCHAR(10);
    DECLARE v_expire DATE;
    DECLARE v_available INT DEFAULT 0;
    DECLARE v_borrowing INT DEFAULT 0;
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        SET p_record_id = 0;
        SET p_result_msg = '取书失败：数据库异常，事务已回滚';
    END;

    START TRANSACTION;

    SELECT student_id, book_id, status, expire_date
    INTO v_student_id, v_book_id, v_status, v_expire
    FROM reservation WHERE reservation_id = p_reservation_id FOR UPDATE;

    IF v_status IS NULL THEN
        ROLLBACK;
        SET p_record_id = 0;
        SET p_result_msg = '取书失败：预定记录不存在';
    ELSEIF v_status <> '待取书' THEN
        ROLLBACK;
        SET p_record_id = 0;
        SET p_result_msg = '取书失败：该预定当前不可取书';
    ELSEIF v_expire < CURDATE() THEN
        UPDATE reservation SET status = '已过期' WHERE reservation_id = p_reservation_id;
        ROLLBACK;
        SET p_record_id = 0;
        SET p_result_msg = '取书失败：预定已过期';
    ELSEIF p_is_librarian = 0 AND v_student_id <> p_operator_id THEN
        ROLLBACK;
        SET p_record_id = 0;
        SET p_result_msg = '取书失败：只能取本人预定的图书';
    ELSE
        SELECT available_copies INTO v_available FROM book WHERE book_id = v_book_id FOR UPDATE;

        IF v_available IS NULL OR v_available <= 0 THEN
            ROLLBACK;
            SET p_record_id = 0;
            SET p_result_msg = '取书失败：图书暂无库存，请稍后再试';
        ELSE
            SELECT COUNT(*) INTO v_borrowing
            FROM borrow_record
            WHERE student_id = v_student_id AND book_id = v_book_id AND status IN ('借阅中', '已逾期');

            IF v_borrowing > 0 THEN
                ROLLBACK;
                SET p_record_id = 0;
                SET p_result_msg = '取书失败：您已借阅此书且未归还';
            ELSE
                INSERT INTO borrow_record (student_id, book_id, librarian_borrow_id, due_date, status)
                VALUES (
                    v_student_id, v_book_id,
                    IF(p_is_librarian = 1, p_operator_id, NULL),
                    DATE_ADD(CURDATE(), INTERVAL p_borrow_days DAY), '借阅中'
                );

                SET p_record_id = LAST_INSERT_ID();

                UPDATE book SET available_copies = available_copies - 1 WHERE book_id = v_book_id;
                UPDATE reservation SET status = '已取书' WHERE reservation_id = p_reservation_id;

                COMMIT;
                SET p_result_msg = CONCAT('取书成功，借阅编号：', p_record_id);
            END IF;
        END IF;
    END IF;
END$$

DELIMITER ;
