USE library_db;

DELIMITER $$

-- 函数：计算借阅记录的违期罚金（每天 0.5 元）
DROP FUNCTION IF EXISTS fn_calc_overdue_fine$$
CREATE FUNCTION fn_calc_overdue_fine(p_record_id INT)
RETURNS DECIMAL(10,2)
READS SQL DATA
DETERMINISTIC
BEGIN
    DECLARE v_due_date DATE;
    DECLARE v_return_date DATETIME;
    DECLARE v_overdue_days INT DEFAULT 0;
    DECLARE v_fine DECIMAL(10,2) DEFAULT 0.00;
    DECLARE v_daily_rate DECIMAL(10,2) DEFAULT 0.50;

    SELECT due_date, return_date INTO v_due_date, v_return_date
    FROM borrow_record WHERE record_id = p_record_id;

    IF v_due_date IS NULL THEN
        RETURN 0.00;
    END IF;

    IF v_return_date IS NULL THEN
        SET v_overdue_days = GREATEST(0, DATEDIFF(CURDATE(), v_due_date));
    ELSE
        SET v_overdue_days = GREATEST(0, DATEDIFF(DATE(v_return_date), v_due_date));
    END IF;

    SET v_fine = v_overdue_days * v_daily_rate;
    RETURN v_fine;
END$$

-- 函数：获取图书可借册数
DROP FUNCTION IF EXISTS fn_get_available_copies$$
CREATE FUNCTION fn_get_available_copies(p_book_id INT)
RETURNS INT
READS SQL DATA
DETERMINISTIC
BEGIN
    DECLARE v_copies INT DEFAULT 0;
    SELECT available_copies INTO v_copies FROM book WHERE book_id = p_book_id;
    RETURN IFNULL(v_copies, 0);
END$$

DELIMITER ;
