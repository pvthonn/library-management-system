USE library_db;

INSERT INTO book_category (category_name, description) VALUES
('计算机科学', '编程、算法、人工智能等'),
('文学', '小说、散文、诗歌等'),
('经济管理', '经济学、管理学相关'),
('自然科学', '数学、物理、化学等');

-- 密码均为 123456 (werkzeug scrypt hash)
INSERT INTO student (student_id, name, gender, department, phone, email, password_hash) VALUES
('PB23111575', '赵昶斌', '男', '计算机科学与技术', '13800001111', 'zhao@stu.edu.cn',
 'scrypt:32768:8:1$wHGjg1VcxEevq1qT$f44e062a7335b3e2c8e83964d538afcba2ac0efc0843643028f6f2056821d5d34879794709f5e5806ffd8fe3cf574ad1303dcc107d5f8bda8a1ee62e006f3e13'),
('PB23110001', '李明', '男', '软件工程', '13800002222', 'li@stu.edu.cn',
 'scrypt:32768:8:1$wHGjg1VcxEevq1qT$f44e062a7335b3e2c8e83964d538afcba2ac0efc0843643028f6f2056821d5d34879794709f5e5806ffd8fe3cf574ad1303dcc107d5f8bda8a1ee62e006f3e13'),
('PB23110002', '王芳', '女', '信息安全', '13800003333', 'wang@stu.edu.cn',
 'scrypt:32768:8:1$wHGjg1VcxEevq1qT$f44e062a7335b3e2c8e83964d538afcba2ac0efc0843643028f6f2056821d5d34879794709f5e5806ffd8fe3cf574ad1303dcc107d5f8bda8a1ee62e006f3e13');

INSERT INTO librarian (librarian_id, name, phone, email, password_hash) VALUES
('LIB001', '张馆员', '13900001111', 'zhang@lib.edu.cn',
 'scrypt:32768:8:1$wHGjg1VcxEevq1qT$f44e062a7335b3e2c8e83964d538afcba2ac0efc0843643028f6f2056821d5d34879794709f5e5806ffd8fe3cf574ad1303dcc107d5f8bda8a1ee62e006f3e13'),
('LIB002', '刘管理员', '13900002222', 'liu@lib.edu.cn',
 'scrypt:32768:8:1$wHGjg1VcxEevq1qT$f44e062a7335b3e2c8e83964d538afcba2ac0efc0843643028f6f2056821d5d34879794709f5e5806ffd8fe3cf574ad1303dcc107d5f8bda8a1ee62e006f3e13');

INSERT INTO book (isbn, title, author, publisher, publish_date, category_id, description, total_copies, available_copies) VALUES
('9787111544937', '数据库系统概论', '王珊', '高等教育出版社', '2014-09-01', 1, '经典数据库教材，涵盖关系模型、SQL、规范化理论等。', 5, 5),
('9787111213826', '算法导论', 'Thomas H. Cormen', '机械工业出版社', '2012-12-01', 1, '计算机算法领域的权威著作。', 3, 3),
('9787020002207', '红楼梦', '曹雪芹', '人民文学出版社', '1996-12-01', 2, '中国古典四大名著之一。', 10, 10),
('9787300123456', '管理学原理', '斯蒂芬·罗宾斯', '中国人民大学出版社', '2018-03-01', 3, '管理学入门经典教材。', 4, 4),
('9787115352460', 'Python编程：从入门到实践', 'Eric Matthes', '人民邮电出版社', '2016-07-01', 1, 'Python 入门与实践指南。', 6, 6);

INSERT INTO reservation (student_id, book_id, reserve_date, expire_date, status) VALUES
('PB23110001', 2, '2026-05-20 10:00:00', '2026-06-20', '待取书');
