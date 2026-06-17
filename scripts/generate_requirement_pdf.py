# -*- coding: utf-8 -*-
"""生成需求分析 PDF 与课程设计最终报告 PDF"""
from pathlib import Path
from datetime import date

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image

BASE = Path(__file__).resolve().parent.parent
DOCS = BASE / "docs"
ER_PNG = DOCS / "er_diagram.png"
REQ_PDF = DOCS / "数据库需求分析提交-赵昶斌-PB23111575.pdf"
FINAL_PDF = DOCS / "数据库报告提交-赵昶斌-PB23111575.pdf"

FONT_PATH = Path("C:/Windows/Fonts/msyh.ttc")
if FONT_PATH.exists():
    pdfmetrics.registerFont(TTFont("YaHei", str(FONT_PATH)))
    FONT = "YaHei"
else:
    FONT = "Helvetica"


def styles():
    getSampleStyleSheet()
    return {
        "title": ParagraphStyle("title", fontName=FONT, fontSize=22, leading=28, alignment=TA_CENTER, spaceAfter=20),
        "h1": ParagraphStyle("h1", fontName=FONT, fontSize=16, leading=22, spaceBefore=16, spaceAfter=8, textColor=colors.HexColor("#1a5276")),
        "h2": ParagraphStyle("h2", fontName=FONT, fontSize=13, leading=18, spaceBefore=12, spaceAfter=6, textColor=colors.HexColor("#2874a6")),
        "body": ParagraphStyle("body", fontName=FONT, fontSize=10.5, leading=16),
        "center": ParagraphStyle("center", fontName=FONT, fontSize=14, leading=22, alignment=TA_CENTER),
    }


def ensure_er_diagram() -> Path:
    """使用 docs/er_diagram.png（AI 生成的标准 E-R 图，含全部实体与联系）"""
    if not ER_PNG.exists():
        raise FileNotFoundError(f"缺少 ER 图文件: {ER_PNG}")
    return ER_PNG
def _cover(st, story, subtitle):
    story.append(Spacer(1, 3 * cm))
    story.append(Paragraph("数据库系统及应用", st["title"]))
    story.append(Paragraph(subtitle, st["title"]))
    story.append(Spacer(1, 1.5 * cm))
    for line in [
        "课题名称：图书馆信息管理系统",
        "学　　号：PB23111575",
        "姓　　名：赵昶斌",
        f"日　　期：{date.today().strftime('%Y年%m月%d日')}",
    ]:
        story.append(Paragraph(line, st["center"]))


def _table(st, story, title, headers, rows, col_widths):
    story.append(Paragraph(title, st["h2"]))
    data = [headers] + rows
    t = Table(data, colWidths=col_widths)
    t.setStyle(TableStyle([
        ("FONT", (0, 0), (-1, -1), FONT, 9),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2874a6")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f4f6f7")]),
    ]))
    story.append(t)
    story.append(Spacer(1, 0.3 * cm))


def build_requirement_pdf(st, er_png):
    doc = SimpleDocTemplate(str(REQ_PDF), pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm, topMargin=2 * cm, bottomMargin=2 * cm)
    story = []
    _cover(st, story, "课程设计 — 需求分析与概要设计")
    story.append(PageBreak())
    story.append(Paragraph("1. 项目背景", st["h1"]))
    story.append(Paragraph("本项目基于 B/S 架构，使用 Python Flask + MySQL 8.0 实现图书馆信息管理系统，支持学生自助借还书与在线缴纳违期罚金。", st["body"]))
    story.append(Paragraph("2. 功能需求", st["h1"]))
    story.append(Paragraph(
        "<b>学生端：</b>借书、预定、<b>自助还书</b>、<b>在线缴违期罚金</b>、查看记录、下载电子书。<br/>"
        "<b>馆员端：</b>图书 CRUD、媒体管理、代办借还、代收罚金、用户管理。",
        st["body"],
    ))
    story.append(Paragraph("3. ER 图", st["h1"]))
    if er_png.exists():
        story.append(Image(str(er_png), width=17 * cm, height=12 * cm))
    story.append(Paragraph(
        "实体联系：学生 1:N 借阅/预定；图书 N:1 分类，1:N 借阅/预定/媒体；"
        "借阅 1:1 违期；馆员 1:N 办理借还；学生缴纳罚金（虚线联系）。",
        st["body"],
    ))
    doc.build(story)
    print(f"需求分析 PDF: {REQ_PDF}")


def build_final_pdf(st, er_png):
    doc = SimpleDocTemplate(str(FINAL_PDF), pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm, topMargin=2 * cm, bottomMargin=2 * cm)
    story = []
    _cover(st, story, "课程设计 — 完整报告")
    story.append(PageBreak())

    story.append(Paragraph("1. 需求分析", st["h1"]))
    _table(st, story, "1.1 数据实体", ["实体", "说明", "关键操作"],
           [["学生", "系统使用者", "借书/还书/缴罚金"],
            ["图书", "馆藏资源", "检索/借阅"],
            ["借阅记录", "借还过程", "自助还书"],
            ["违期记录", "罚金管理", "在线缴费"]], [3 * cm, 5 * cm, 6 * cm])
    story.append(Paragraph(
        "1.2 学生端新增：<b>自助还书</b>（借阅记录页，可勾选同时缴罚金）；"
        "<b>在线缴违期费</b>（违期管理页，对已归还未缴清记录缴费）。馆员端保留代办借还与代收功能。",
        st["body"],
    ))

    story.append(Paragraph("2. 概要设计 — ER 图", st["h1"]))
    if er_png.exists():
        story.append(Image(str(er_png), width=17 * cm, height=12 * cm))
    story.append(Paragraph(
        "标准 E-R 图包含 8 个实体及全部联系：借阅、预定、属于、被借、被预定、产生、办理借还、"
        "拥有媒体、缴纳罚金（虚线）。关系菱形标注中文含义，连线标注 1:N 基数。",
        st["body"],
    ))

    story.append(Paragraph("3. 数据库设计", st["h1"]))
    _table(st, story, "3.1 存储过程与事务", ["类型", "名称", "说明"],
           [["存储过程", "sp_return_book", "馆员/学生归还，可选同时缴罚金"],
            ["存储过程", "sp_pay_overdue_fine", "学生/馆员缴纳违期罚金"],
            ["存储过程", "sp_borrow_book", "事务内借书减库存"],
            ["函数", "fn_calc_overdue_fine", "0.5元/天计算罚金"],
            ["触发器", "trg_return_after_update", "归还时恢复库存并写违期"]], [2.5 * cm, 5 * cm, 7 * cm])

    story.append(Paragraph("4. 系统实现", st["h1"]))
    story.append(Paragraph(
        "技术栈：Flask + PyMySQL + Bootstrap 5。核心路由："
        "POST /borrow/&lt;id&gt;/self-return（学生还书）、"
        "POST /overdue/&lt;id&gt;/pay（缴罚金）。"
        "业务层 app/business.py 统一调用 sp_return_book 与 sp_pay_overdue_fine。",
        st["body"],
    ))

    story.append(Paragraph("5. 测试与演示", st["h1"]))
    _table(st, story, "5.1 测试账号", ["角色", "账号", "密码"],
           [["学生", "PB23111575", "123456"], ["馆员", "LIB001", "123456"]], [3 * cm, 5 * cm, 4 * cm])
    story.append(Paragraph(
        "演示：学生借书 → 借阅页自助还书（逾期勾选缴罚金）；或还书后在违期页在线缴费。",
        st["body"],
    ))

    doc.build(story)
    print(f"最终报告 PDF: {FINAL_PDF}")


def main():
    DOCS.mkdir(parents=True, exist_ok=True)
    er_png = ensure_er_diagram()
    st = styles()
    build_requirement_pdf(st, er_png)
    build_final_pdf(st, er_png)


if __name__ == "__main__":
    main()
