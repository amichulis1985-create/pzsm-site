from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from pathlib import Path

OUT = Path(__file__).parent / "downloads" / "nomenclature-pzsm.pdf"
PAGE_W, PAGE_H = landscape(A4)
GRAPHITE = HexColor("#302E2E")
LIME = HexColor("#D7FF00")
GREY = HexColor("#88898C")
LIGHT = HexColor("#F2F2F2")
WHITE = HexColor("#FFFFFF")

pdfmetrics.registerFont(TTFont("DV", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DVB", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"))

widths = [100, 150, 200, 250, 300, 400]
whole = {100: 64, 150: 42, 200: 32, 250: 25, 300: 21, 400: 16}
settings = {
    "D350": (["B2,0"], [5.5, 8.2, 10.9, 13.7, 16.4, 21.9]),
    "D400": (["B2,0"], [6.3, 9.4, 12.5, 15.6, 18.8, 25.0]),
    "D500": (["B2,5", "B3,5"], [7.8, 11.7, 15.6, 19.5, 23.4, 31.3]),
    "D600": (["B2,5", "B3,5"], [9.4, 14.1, 18.8, 23.4, 28.1, 37.5]),
}

rows = []
for density, (classes, weights) in settings.items():
    for strength in classes:
        for idx, width in enumerate(widths):
            rows.append({
                "density": density,
                "strength": strength,
                "size": f"625 x {width} x 250",
                "purpose": "Перегородки и внутренние стены" if width < 200 else "Наружные и внутренние стены",
                "volume": 0.625 * width / 1000 * 0.25,
                "whole": whole[width],
                "weight": weights[idx],
            })

pages = [rows[0:12], rows[12:24], rows[24:36]]
columns = [
    ("Плотность", 70), ("Класс", 58), ("Размер, мм\nД x Ш x В", 112),
    ("Назначение", 238), ("Объем блока, м3", 100),
    ("Целых блоков\nв 1 м3", 88), ("Масса, кг", 76)
]

def draw_logo_mark(c, x, y, size=34):
    gap = 2
    cell = (size-gap)/2
    c.setFillColor(LIME)
    for dx, dy in [(0, cell+gap), (cell+gap, cell+gap), (0, 0), (cell+gap, 0)]:
        c.rect(x+dx, y+dy, cell, cell, fill=1, stroke=0)
    c.setFillColor(GRAPHITE)
    c.rect(x+cell*.52, y+cell+gap, 1.5, cell*.46, fill=1, stroke=0)
    c.rect(x+cell+gap, y+cell+gap+cell*.62, cell*.65, 1.5, fill=1, stroke=0)
    c.rect(x+cell+gap, y+cell+gap+cell*.32, cell*.65, 1.5, fill=1, stroke=0)
    c.rect(x+cell*.56, y+cell*.55, cell*.44, 1.5, fill=1, stroke=0)
    c.rect(x+cell+gap+cell*.30, y, 1.5, cell*.48, fill=1, stroke=0)
    c.rect(x+cell+gap+cell*.68, y, 1.5, cell*.48, fill=1, stroke=0)

def text(c, x, y, value, font="DV", size=8, color=GRAPHITE):
    c.setFont(font, size)
    c.setFillColor(color)
    c.drawString(x, y, value)

def draw_page(c, page_rows, page_no):
    margin = 34
    c.setFillColor(WHITE)
    c.rect(0, 0, PAGE_W, PAGE_H, fill=1, stroke=0)
    draw_logo_mark(c, margin, PAGE_H-70, 36)
    text(c, margin+49, PAGE_H-47, "ПРИМОРСКИЙ ЗАВОД СТРОИТЕЛЬНЫХ МАТЕРИАЛОВ", "DVB", 9)
    text(c, margin+49, PAGE_H-61, "Предварительная номенклатура газобетонных блоков", "DV", 8, GREY)
    c.setFillColor(LIME)
    c.rect(PAGE_W-155, PAGE_H-70, 121, 36, fill=1, stroke=0)
    text(c, PAGE_W-144, PAGE_H-50, "ДЛЯ ПРОЕКТИРОВАНИЯ", "DVB", 8)
    text(c, PAGE_W-144, PAGE_H-62, "Версия 16.07.2026", "DV", 7)

    title_y = PAGE_H-114
    text(c, margin, title_y, "ПЛАНИРУЕМЫЕ РАЗМЕРЫ БЛОКОВ", "DVB", 20)
    text(c, margin, title_y-21, "Базовая длина 625 мм. Высота 250 мм. Цены в документе не приводятся.", "DV", 9, GREY)

    table_top = title_y-49
    table_x = margin
    header_h = 34
    row_h = 25
    c.setFillColor(GRAPHITE)
    c.rect(table_x, table_top-header_h, sum(w for _, w in columns), header_h, fill=1, stroke=0)
    x = table_x
    for label, width in columns:
        for line_index, line in enumerate(label.split("\n")):
            text(c, x+6, table_top-14-line_index*10, line, "DVB", 6.7, WHITE)
        x += width
    y = table_top-header_h
    for idx, row in enumerate(page_rows):
        y -= row_h
        c.setFillColor(LIGHT if idx % 2 == 0 else WHITE)
        c.rect(table_x, y, sum(w for _, w in columns), row_h, fill=1, stroke=0)
        vals = [
            row["density"], row["strength"], row["size"], row["purpose"],
            f'{row["volume"]:.4f}'.replace(".", ","), str(row["whole"]),
            f'{row["weight"]:.1f}'.replace(".", ",")
        ]
        x = table_x
        for col, ((_, width), val) in enumerate(zip(columns, vals)):
            text(c, x+6, y+9, val, "DVB" if col == 0 else "DV", 7.1)
            x += width
    bottom = y
    c.setStrokeColor(HexColor("#D0D0D0"))
    c.setLineWidth(.5)
    x = table_x
    for _, width in columns:
        c.line(x, table_top, x, bottom)
        x += width
    c.line(x, table_top, x, bottom)
    c.line(table_x, bottom, table_x+sum(w for _, w in columns), bottom)

    note_y = 66
    c.setFillColor(LIME)
    c.rect(margin, note_y, 5, 42, fill=1, stroke=0)
    text(c, margin+16, note_y+27, "ВАЖНО", "DVB", 8)
    text(c, margin+16, note_y+13, "Номенклатура является предварительной и может быть уточнена до начала серийного производства.", "DV", 8, GREY)
    text(c, margin, 25, "ООО «Приморский завод строительных материалов»  |  Промышленный парк «Большой Камень»  |  Приморский край", "DV", 7, GREY)
    text(c, PAGE_W-58, 25, f"{page_no} / 3", "DVB", 7, GREY)

c = canvas.Canvas(str(OUT), pagesize=landscape(A4))
c.setTitle("Предварительная номенклатура блоков ПЗСМ")
c.setAuthor("ООО ПЗСМ")
for page_no, page_rows in enumerate(pages, start=1):
    draw_page(c, page_rows, page_no)
    c.showPage()
c.save()
print(OUT)
