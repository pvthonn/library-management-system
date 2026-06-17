# 图书馆信息管理系统 — 课程设计报告

**学号：** PB23111575  
**姓名：** 赵昶斌  
**课题：** 图书馆信息管理系统  
**日期：** 2026年5月30日  

---

## 1. 项目背景与目标

随着高校馆藏规模不断扩大，传统手工登记方式难以满足图书检索、借阅、预定与违期管理等需求。本项目设计并实现了一个基于 **B/S 架构** 的图书馆信息管理系统，后台采用 **MySQL 8.0**，前端采用 **Python Flask + Bootstrap 5**，为**学生**和**图书管理员**提供完整的 Web 业务功能。

**建设目标：**

- 覆盖课题要求的全部实体：学生、馆员、图书、借阅、预定、违期及多媒体资源
- 学生端支持自助借书、**自助还书**、**在线缴纳违期罚金**
- 馆员端支持图书维护、代办借还、代收罚金与用户管理
- 数据库满足 **3NF**，并实现存储过程、函数、触发器、事务四项要求

---

## 2. 需求分析

### 2.1 数据需求

| 实体 | 主要属性 | 说明 |
|------|----------|------|
| 学生 | 学号、姓名、性别、院系、联系方式、密码 | 借书、还书、预定、缴罚金 |
| 图书管理员 | 工号、姓名、联系方式、密码 | 借还书代办、图书维护 |
| 图书 | ISBN、书名、作者、出版社、分类、库存 | 馆藏核心资源 |
| 图书分类 | 分类编号、分类名称 | 独立分类表，满足 3NF |
| 借阅记录 | 学生、图书、借出/应还/归还日期、状态 | 含馆员办理与学生自助还书 |
| 预定记录 | 学生、图书、预定/过期日期、状态 | 库存不足时可预定 |
| 违期记录 | 借阅记录、违期天数、罚金、缴纳状态 | 支持学生在线缴费 |
| 媒体资源 | 关联对象、媒体类型、文件路径 | 图片/视频/文件统一管理 |

### 2.2 功能需求

#### 学生端

- 登录/退出系统
- 浏览、搜索图书（书名、作者、ISBN、分类）
- 查看图书详情（封面、介绍视频、电子书下载）
- **在线借书**（库存充足时）
- **自助还书**（借阅中/已逾期记录，可勾选同时缴罚金）
- **在线缴纳违期罚金**（违期管理页，对已归还未缴清记录缴费）
- 预定图书、取消预定
- 查看个人借阅、预定、违期记录及首页统计

#### 管理员端

- 图书信息增删改查，上传封面/视频/电子书
- 代办借书、**确认归还**（可代收罚金）
- 查看全部借阅、预定、违期记录
- **标记违期罚金已缴**（馆员代收）
- 用户管理（学生/馆员列表）
- 首页统计：馆藏量、在借数、待取预定、未缴罚金

### 2.3 非功能需求

- 数据库：MySQL 8.0；架构：B/S；开发语言：Python 3 + Flask
- 安全：密码 scrypt 哈希、Session 鉴权、角色权限、学生只能操作本人记录
- 一致性：借还书与缴罚金采用存储过程 + 事务，触发器维护库存与违期记录

---

## 3. 概要设计

### 3.1 系统架构

```
浏览器 (Bootstrap 5)
       │ HTTP
Flask 应用层 (Blueprint: 认证/图书/借阅/预定/违期/用户)
       │ PyMySQL + 存储过程调用
MySQL (8 表 + 函数 + 存储过程 + 触发器)
       │
uploads/ (images | videos | files)
```

### 3.2 ER 图与主要关系

标准 E-R 图（见 `docs/er_diagram.png`）包含 **7 个实体**（图书分类已作为 `category_name` 属性并入图书实体）：

| 联系 | 类型 | 说明 |
|------|------|------|
| 学生 — 借阅记录 | 1:N | 借阅 |
| 学生 — 预定记录 | 1:N | 预定 |
| 学生 — 违期记录 | 1:N | 缴纳罚金（虚线） |
| 图书 — 借阅记录 | 1:N | 被借 |
| 图书 — 预定记录 | 1:N | 被预定 |
| 图书 — 媒体资源 | 1:N | 拥有媒体 |
| 借阅记录 — 违期记录 | 1:1 | 产生 |
| 馆员 — 借阅记录 | 1:N | 办理借还 |

> 图书实体含 `category_name`（分类名称）属性；逻辑库中仍用 `book_category` 表满足 3NF，ER 图为概要设计简化表示。

### 3.3 学生还书/缴罚金业务流程

```mermaid
sequenceDiagram
    participant S as 学生
    participant W as Web前端
    participant F as Flask
    participant DB as MySQL

    S->>W: 借阅记录页点击「自助还书」
    W->>F: POST /borrow/id/self-return
    F->>DB: CALL sp_return_book(记录ID, 学号, 学生, 是否缴罚金)
    DB->>DB: UPDATE borrow_record 已归还
    DB->>DB: 触发器 trg_return_after_update 恢复库存/写违期
    DB->>DB: 若勾选缴罚金则 UPDATE overdue_record
    DB-->>F: 归还成功
    F-->>S: 跳转借阅列表

    S->>W: 违期页点击「在线缴罚金」
    W->>F: POST /overdue/id/pay
    F->>DB: CALL sp_pay_overdue_fine(违期ID, 学号, 学生)
    DB-->>F: 缴纳成功
    F-->>S: 跳转违期列表
```

---

## 4. 数据库逻辑设计

### 4.1 关系模式（3NF）

**student**(<u>student_id</u>, name, gender, department, phone, email, password_hash, avatar_path, created_at)

**librarian**(<u>librarian_id</u>, name, phone, email, password_hash, avatar_path, created_at)

**book_category**(<u>category_id</u>, category_name, description)

**book**(<u>book_id</u>, isbn, title, author, publisher, publish_date, category_id→book_category, description, cover_image_path, intro_video_path, ebook_file_path, total_copies, available_copies, created_at)

**borrow_record**(<u>record_id</u>, student_id→student, book_id→book, librarian_borrow_id→librarian, librarian_return_id→librarian（自助还书时为 NULL）, borrow_date, due_date, return_date, status)

**reservation**(<u>reservation_id</u>, student_id→student, book_id→book, reserve_date, expire_date, status)

**overdue_record**(<u>overdue_id</u>, record_id→borrow_record, overdue_days, fine_amount, status, created_at, paid_at)

**media_asset**(<u>asset_id</u>, ref_type, ref_id, media_type, file_name, file_path, file_size, uploader_id, upload_time)

### 4.2 第三范式说明

- **图书与分类**：`category_name` 独立为 `book_category`，消除 book 表传递依赖
- **违期与借阅**：违期天数、罚金、缴纳状态独立为 `overdue_record`，避免 borrow 表冗余

### 4.3 存储过程、函数、触发器与事务

| 类型 | 名称 | 用途 |
|------|------|------|
| 函数 | fn_calc_overdue_fine | 按违期天数 × 0.5 元/天计算罚金 |
| 函数 | fn_get_available_copies | 查询图书可借册数 |
| 存储过程 | sp_borrow_book | 事务内办理借书并减库存 |
| 存储过程 | sp_reserve_book | 办理图书预定 |
| **存储过程** | **sp_return_book** | **馆员/学生归还图书，可选同时缴罚金（事务）** |
| **存储过程** | **sp_pay_overdue_fine** | **学生/馆员缴纳违期罚金（事务，校验归属）** |
| 触发器 | trg_borrow_after_insert | 借书后库存为 0 时取消待取预定 |
| 触发器 | trg_return_after_update | 归还时恢复库存，逾期则写入违期记录 |
| 触发器 | trg_borrow_before_insert | 禁止应还日期早于今天 |
| 事务 | 上述存储过程内部 | START TRANSACTION … COMMIT/ROLLBACK |

---

## 5. 系统实现说明

### 5.1 项目结构

```
library-system/
├── sql/                 # 建表、种子数据、函数、存储过程、触发器
├── app/
│   ├── routes/          # auth, books, borrow, reserve, overdue, users
│   ├── business.py      # 还书/缴罚金业务封装
│   ├── templates/       # Jinja2 页面
│   └── static/
├── uploads/             # 媒体文件
├── docs/                # 报告、ER 图
├── scripts/             # init_db.ps1、PDF 生成、回归测试
└── run.py
```

### 5.2 核心实现

- **学生自助还书**：`POST /borrow/<record_id>/self-return` → `sp_return_book`
- **馆员确认归还**：`POST /borrow/<record_id>/return` → 同一存储过程，`p_is_librarian=1`
- **学生/馆员缴罚金**：`POST /overdue/<overdue_id>/pay` → `sp_pay_overdue_fine`
- **权限控制**：存储过程内校验 `student_id` 与操作者一致；Flask 层 `@login_required` + 角色判断

### 5.3 界面说明

| 页面 | 学生 | 馆员 |
|------|------|------|
| 借阅记录 | 自助还书、预估罚金 | 代办借还 |
| 违期管理 | 在线缴罚金 | 标记已缴/代收 |
| 图书详情 | 借书、预定 | 编辑、删除、上传媒体 |

---

## 6. 测试说明

### 6.1 测试账号

| 角色 | 账号 | 密码 |
|------|------|------|
| 学生 | PB23111575 | 123456 |
| 馆员 | LIB001 | 123456 |

### 6.2 建议演示流程

1. 学生登录 → 借书 → 在借阅页 **自助还书**（逾期时可勾选缴罚金）
2. 或：先逾期 → 还书时不缴罚金 → 在违期页 **在线缴罚金**
3. 馆员登录 → 代办借还、代收罚金、图书与媒体管理

### 6.3 自动化测试

运行 `python scripts/test_regression.py` 验证登录、还书、缴罚金、媒体上传等核心流程。

---

## 附录：启动方式

```powershell
# 初始化数据库
powershell -ExecutionPolicy Bypass -File scripts/init_db.ps1

# 启动系统
pip install -r requirements.txt
python run.py
```

访问 http://127.0.0.1:5000
