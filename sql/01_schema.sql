-- 图书馆信息管理系统 - 数据库模式 (3NF)
DROP DATABASE IF EXISTS library_db;
CREATE DATABASE library_db DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE library_db;

-- 图书分类（消除 book 表传递依赖）
CREATE TABLE book_category (
    category_id   INT AUTO_INCREMENT PRIMARY KEY,
    category_name VARCHAR(50) NOT NULL UNIQUE,
    description   VARCHAR(200) DEFAULT NULL
) ENGINE=InnoDB;

-- 学生
CREATE TABLE student (
    student_id   VARCHAR(20) PRIMARY KEY,
    name         VARCHAR(50) NOT NULL,
    gender       ENUM('男','女') DEFAULT '男',
    department   VARCHAR(80) NOT NULL,
    phone        VARCHAR(20) DEFAULT NULL,
    email        VARCHAR(80) DEFAULT NULL,
    password_hash VARCHAR(255) NOT NULL,
    avatar_path  VARCHAR(255) DEFAULT NULL,
    created_at   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- 图书管理员
CREATE TABLE librarian (
    librarian_id  VARCHAR(20) PRIMARY KEY,
    name          VARCHAR(50) NOT NULL,
    phone         VARCHAR(20) DEFAULT NULL,
    email         VARCHAR(80) DEFAULT NULL,
    password_hash VARCHAR(255) NOT NULL,
    avatar_path   VARCHAR(255) DEFAULT NULL,
    created_at    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- 图书
CREATE TABLE book (
    book_id           INT AUTO_INCREMENT PRIMARY KEY,
    isbn              VARCHAR(20) NOT NULL UNIQUE,
    title             VARCHAR(200) NOT NULL,
    author            VARCHAR(100) NOT NULL,
    publisher         VARCHAR(100) DEFAULT NULL,
    publish_date      DATE DEFAULT NULL,
    category_id       INT NOT NULL,
    description       TEXT,
    cover_image_path  VARCHAR(255) DEFAULT NULL,
    intro_video_path  VARCHAR(255) DEFAULT NULL,
    ebook_file_path   VARCHAR(255) DEFAULT NULL,
    total_copies      INT NOT NULL DEFAULT 1,
    available_copies  INT NOT NULL DEFAULT 1,
    created_at        DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_book_category FOREIGN KEY (category_id) REFERENCES book_category(category_id),
    CONSTRAINT chk_copies CHECK (total_copies >= 0 AND available_copies >= 0 AND available_copies <= total_copies)
) ENGINE=InnoDB;

CREATE INDEX idx_book_title ON book(title);
CREATE INDEX idx_book_author ON book(author);

-- 借阅记录
CREATE TABLE borrow_record (
    record_id          INT AUTO_INCREMENT PRIMARY KEY,
    student_id         VARCHAR(20) NOT NULL,
    book_id            INT NOT NULL,
    librarian_borrow_id VARCHAR(20) DEFAULT NULL,
    librarian_return_id VARCHAR(20) DEFAULT NULL,
    borrow_date        DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    due_date           DATE NOT NULL,
    return_date        DATETIME DEFAULT NULL,
    status             ENUM('借阅中','已归还','已逾期') NOT NULL DEFAULT '借阅中',
    CONSTRAINT fk_borrow_student FOREIGN KEY (student_id) REFERENCES student(student_id),
    CONSTRAINT fk_borrow_book FOREIGN KEY (book_id) REFERENCES book(book_id),
    CONSTRAINT fk_borrow_librarian FOREIGN KEY (librarian_borrow_id) REFERENCES librarian(librarian_id)
) ENGINE=InnoDB;

CREATE INDEX idx_borrow_student ON borrow_record(student_id);
CREATE INDEX idx_borrow_status ON borrow_record(status);

-- 预定记录
CREATE TABLE reservation (
    reservation_id INT AUTO_INCREMENT PRIMARY KEY,
    student_id     VARCHAR(20) NOT NULL,
    book_id        INT NOT NULL,
    reserve_date   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    expire_date    DATE NOT NULL,
    status         ENUM('待取书','已取消','已取书','已过期') NOT NULL DEFAULT '待取书',
    CONSTRAINT fk_reserve_student FOREIGN KEY (student_id) REFERENCES student(student_id),
    CONSTRAINT fk_reserve_book FOREIGN KEY (book_id) REFERENCES book(book_id)
) ENGINE=InnoDB;

CREATE INDEX idx_reserve_status ON reservation(status);

-- 违期记录
CREATE TABLE overdue_record (
    overdue_id   INT AUTO_INCREMENT PRIMARY KEY,
    record_id    INT NOT NULL UNIQUE,
    overdue_days INT NOT NULL DEFAULT 0,
    fine_amount  DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    status       ENUM('未缴纳','已缴纳') NOT NULL DEFAULT '未缴纳',
    created_at   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    paid_at      DATETIME DEFAULT NULL,
    CONSTRAINT fk_overdue_record FOREIGN KEY (record_id) REFERENCES borrow_record(record_id)
) ENGINE=InnoDB;

-- 媒体资源（图片/视频/文件统一管理）
CREATE TABLE media_asset (
    asset_id     INT AUTO_INCREMENT PRIMARY KEY,
    ref_type     ENUM('book','student','librarian') NOT NULL,
    ref_id       VARCHAR(20) NOT NULL,
    media_type   ENUM('image','video','file') NOT NULL,
    file_name    VARCHAR(255) NOT NULL,
    file_path    VARCHAR(500) NOT NULL,
    file_size    BIGINT DEFAULT 0,
    uploader_id  VARCHAR(20) DEFAULT NULL,
    upload_time  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE INDEX idx_media_ref ON media_asset(ref_type, ref_id);
