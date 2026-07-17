"""Generate a formatted Excel workbook for a single class-month curriculum."""
import io
import re
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter


# openpyxl rejects ASCII control chars except \t \n \r. Strip everything else
# and also normalize odd unicode whitespace that leaks in from PDF extraction.
_ILLEGAL_XLSX = re.compile(
    r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]"
)


def _s(v):
    """Sanitize a string for Excel: strip control chars, collapse whitespace."""
    if v is None:
        return ""
    if not isinstance(v, str):
        v = str(v)
    v = _ILLEGAL_XLSX.sub(" ", v)
    v = v.replace("\r", " ").replace("\ufeff", "")
    return v


RED = "A72424"
CREAM = "FAF7F2"
SURFACE = "FFFFFF"
MUTED = "F4EFE6"
MUSTARD = "DFA03E"
SAGE = "889C82"
BORDER = "E6DCD1"
TEXT = "2C2726"

TAG_COLORS = {
    "circle":      "F4EFE6",
    "theme":       "F7E7DD",
    "provocation": "F1E5D6",
    "literacy":    "EAE5D6",
    "snack":       "F9F1E4",
    "outdoor":     "E6EEE3",
    "numeracy":    "E6E4EF",
    "creative":    "F4E1E1",
    "stem":        "E1EBF4",
    "showtell":    "F4EBDD",
    "hindi":       "F0DDDD",
}

THIN = Side(border_style="thin", color=BORDER)
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)


def _write_header(ws, curriculum):
    ws.merge_cells("A1:G1")
    c = ws["A1"]
    c.value = f"ATELIER INTERNATIONAL — {curriculum['class_label']} Curriculum"
    c.font = Font(name="Georgia", size=20, bold=True, color=RED)
    c.alignment = Alignment(horizontal="center", vertical="center")
    c.fill = PatternFill("solid", fgColor=CREAM)
    ws.row_dimensions[1].height = 38

    ws.merge_cells("A2:G2")
    c = ws["A2"]
    val = curriculum.get("value", "")
    subtitle = f"Month: {curriculum['month']}  •  Theme: {curriculum['theme']}  •  Hours: {curriculum['hours']}"
    if val:
        subtitle += f"  •  Value: {val}"
    c.value = _s(subtitle)
    c.font = Font(name="Georgia", size=12, italic=True, color=TEXT)
    c.alignment = Alignment(horizontal="center", vertical="center")
    c.fill = PatternFill("solid", fgColor=MUTED)
    ws.row_dimensions[2].height = 24

    ws.merge_cells("A3:G3")
    c = ws["A3"]
    row3 = (f"Letter(s): {curriculum.get('letters','') or '—'}  •  Numbers: {curriculum.get('numbers','')}"
            f"  •  Colour: {curriculum.get('color_of_month','') or '—'}  •  Shape: {curriculum.get('shape_of_month','') or '—'}")
    c.value = _s(row3)
    c.font = Font(name="Arial", size=10, color=TEXT)
    c.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[3].height = 20

    ws.merge_cells("A4:G4")
    c = ws["A4"]
    unit = curriculum.get("unit_overview", "") or curriculum.get("provocation", "")
    c.value = _s(f"Unit Overview:  {unit}")
    c.font = Font(name="Arial", size=10, italic=True, color=RED)
    c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1)
    ws.row_dimensions[4].height = 44

    ws.merge_cells("A5:G5")
    c = ws["A5"]
    c.value = _s(f"Rhymes: {' • '.join(curriculum.get('rhymes', []))}    "
                 f"Stories: {' • '.join(curriculum.get('stories', []))}")
    c.font = Font(name="Arial", size=9, color=TEXT)
    c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.row_dimensions[5].height = 24


def _write_week_table(ws, week, start_row):
    row = start_row
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=7)
    c = ws.cell(row=row, column=1, value=_s(f"WEEK {week['week_number']}"))
    c.font = Font(name="Georgia", size=14, bold=True, color="FFFFFF")
    c.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    c.fill = PatternFill("solid", fgColor=RED)
    ws.row_dimensions[row].height = 26
    row += 1

    # Header row
    headers = ["Time", "Block"] + [_s(d["day_name"]) for d in week["days"]]
    for col, h in enumerate(headers, start=1):
        cell = ws.cell(row=row, column=col, value=h)
        cell.font = Font(name="Arial", size=10, bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor=TEXT)
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = BOX
    ws.row_dimensions[row].height = 22
    row += 1

    # Union of all block titles across the 5 days, preserving order from day 1
    block_keys = []
    for d in week["days"]:
        for b in d["blocks"]:
            key = (b["start"], b["end"], b["title"])
            if key not in block_keys:
                block_keys.append(key)

    for start, end, title in block_keys:
        # Time
        cell = ws.cell(row=row, column=1, value=_s(f"{start}–{end}"))
        cell.font = Font(name="Arial", size=9, bold=True, color=TEXT)
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.fill = PatternFill("solid", fgColor=MUTED)
        cell.border = BOX
        # Block name
        cell = ws.cell(row=row, column=2, value=_s(title))
        cell.font = Font(name="Arial", size=9, bold=True, color=RED)
        cell.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1)
        cell.fill = PatternFill("solid", fgColor=CREAM)
        cell.border = BOX

        # Each day cell
        for d_idx, day in enumerate(week["days"]):
            match = None
            for b in day["blocks"]:
                if (b["start"], b["end"], b["title"]) == (start, end, title):
                    match = b
                    break
            cell = ws.cell(row=row, column=3 + d_idx, value=_s(match["instructions"] if match else "—"))
            fill_color = TAG_COLORS.get(match["tag"], "FFFFFF") if match else "F8F5F0"
            cell.font = Font(name="Arial", size=9, color=TEXT)
            cell.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True, indent=1)
            cell.fill = PatternFill("solid", fgColor=fill_color)
            cell.border = BOX
        ws.row_dimensions[row].height = 80
        row += 1

    return row + 1  # gap row


def build_excel(curriculum) -> bytes:
    wb = Workbook()
    ws = wb.active
    ws.title = _s(f"{curriculum['class_label']} {curriculum['month']}")[:31]

    ws.column_dimensions["A"].width = 12
    ws.column_dimensions["B"].width = 18
    for col in ("C", "D", "E", "F", "G"):
        ws.column_dimensions[col].width = 32

    _write_header(ws, curriculum)
    row = 7
    for week in curriculum["weeks"]:
        row = _write_week_table(ws, week, row)

    # Footer
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=7)
    c = ws.cell(row=row, column=1, value=_s("© Atelier International — Pre-School • Child Care  |  Reggio-Inspired Curriculum"))
    c.font = Font(name="Georgia", size=9, italic=True, color=RED)
    c.alignment = Alignment(horizontal="center", vertical="center")
    c.fill = PatternFill("solid", fgColor=CREAM)
    ws.row_dimensions[row].height = 22

    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    return buf.read()
