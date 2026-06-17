# 图书馆信息管理系统

数据库系统及应用课程设计 — B/S 架构 + Python Flask + MySQL 8.0

**学号：** PB23111575  
**姓名：** 赵昶斌

## 功能

- 学生：借书、预定取书、自助还书、在线缴违期罚金
- 馆员：图书 CRUD、媒体上传（图片/视频/PDF）、代办借还、用户管理
- 数据库：存储过程、函数、触发器、事务

## 快速启动

```powershell
# 1. 初始化数据库（默认 root 密码 123456）
powershell -ExecutionPolicy Bypass -File scripts/init_db.ps1

# 2. 安装依赖并运行
pip install -r requirements.txt
python run.py
```

访问 http://127.0.0.1:5000

## 测试账号

| 角色 | 账号 | 密码 |
|------|------|------|
| 学生 | PB23111575 | 123456 |
| 馆员 | LIB001 | 123456 |

## 文档

- 需求分析 PDF：`docs/数据库需求分析提交-赵昶斌-PB23111575.pdf`（XeLaTeX 编译）
- ER 图：`docs/er_diagram.png`
- 运行截图：`docs/screenshots/`

## 编译报告 PDF

```powershell
powershell -ExecutionPolicy Bypass -File scripts/build_requirement_tex.ps1
```
