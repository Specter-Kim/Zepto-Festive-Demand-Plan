import csv
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo


ROOT = Path(__file__).resolve().parent
PLAN_FIELDS = [
    "sku_id", "sku_name", "category", "clean_weeks", "baseline_units",
    "category_uplift", "planned_weekly_units", "committed_weekly_units",
]
FOCUS_FIELDS = ["week_no", "sku_id", "sku_name", "category", "units_sold"]
PLAN_NUMERIC = {
    "sku_id": int, "clean_weeks": int, "baseline_units": float,
    "category_uplift": float, "planned_weekly_units": float,
    "committed_weekly_units": int,
}
FOCUS_NUMERIC = {"week_no": int, "sku_id": int, "units_sold": int}
CATEGORIES = [
    "Dry Fruits & Gifting", "Pooja & Decor",
    "Snacks & Beverages", "Sweets & Mithai",
]


def read_csv_rows(filename, expected_fields, numeric_fields):
    with open(ROOT / filename, newline="", encoding="utf-8-sig") as source:
        reader = csv.DictReader(source)
        if reader.fieldnames != expected_fields:
            raise ValueError(f"{filename} columns do not match the required export")
        rows = []
        for row in reader:
            rows.append([
                numeric_fields[field](row[field]) if field in numeric_fields else row[field]
                for field in expected_fields
            ])
        return rows


def style_sheet(sheet, table_name=None):
    sheet.freeze_panes = "A2"
    sheet.sheet_view.showGridLines = False
    for cell in sheet[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="17365D")
        cell.alignment = Alignment(vertical="center", wrap_text=True)
    sheet.row_dimensions[1].height = 30
    sheet.auto_filter.ref = sheet.dimensions
    for column in sheet.columns:
        letter = get_column_letter(column[0].column)
        width = min(max(max(len(str(cell.value or "")) for cell in column) + 2, 12), 42)
        sheet.column_dimensions[letter].width = width
    if table_name and sheet.max_row > 1:
        table = Table(displayName=table_name, ref=sheet.dimensions)
        table.tableStyleInfo = TableStyleInfo(
            name="TableStyleMedium2", showFirstColumn=False,
            showLastColumn=False, showRowStripes=True, showColumnStripes=False,
        )
        sheet.add_table(table)


plan_rows = read_csv_rows("sku_plan.csv", PLAN_FIELDS, PLAN_NUMERIC)
focus_rows = read_csv_rows("focus_weeks.csv", FOCUS_FIELDS, FOCUS_NUMERIC)
if len(plan_rows) != 20 or len(focus_rows) != 92:
    raise ValueError("CSV exports have unexpected row counts")

workbook = Workbook()
plan = workbook.active
plan.title = "Plan"
plan.append(PLAN_FIELDS)
for row in plan_rows:
    plan.append(row)
style_sheet(plan, "PlanTable")
for row in range(2, plan.max_row + 1):
    plan.cell(row, 5).number_format = "0.00"
    plan.cell(row, 6).number_format = "0.0000"
    plan.cell(row, 7).number_format = "0.0"

focus = workbook.create_sheet("Focus Weeks")
focus.append(FOCUS_FIELDS)
for row in focus_rows:
    focus.append(row)
style_sheet(focus, "FocusWeeksTable")

category_view = workbook.create_sheet("Category View")
category_view.append([
    "category", "planned_weekly_units", "committed_weekly_units", "gap", "gap_pct",
])
for row_number, category in enumerate(CATEGORIES, start=2):
    category_view.cell(row_number, 1, category)
    category_view.cell(
        row_number, 2,
        f'=SUMIF(Plan!$C$2:$C$21,A{row_number},Plan!$G$2:$G$21)',
    )
    category_view.cell(
        row_number, 3,
        f'=SUMIF(Plan!$C$2:$C$21,A{row_number},Plan!$H$2:$H$21)',
    )
    category_view.cell(row_number, 4, f"=C{row_number}-B{row_number}")
    category_view.cell(row_number, 5, f"=D{row_number}/B{row_number}")
category_view.append([
    "Total", "=SUM(B2:B5)", "=SUM(C2:C5)", "=C6-B6", "=D6/B6",
])
style_sheet(category_view)
for row_number in range(2, 7):
    category_view.cell(row_number, 5).number_format = "0.00%"
for cell in category_view[6]:
    cell.font = Font(bold=True)

focus_stats = workbook.create_sheet("Focus Stats")
stats_headers = [
    "sku_id", "sku_name", "category", "n_weeks", "baseline_mean", "median",
    "mean_minus_median", "sd", "standard_error", "margin_of_error", "ci_low",
    "ci_high", "category_uplift", "planned_weekly_units",
    "committed_weekly_units", "planned_sd", "cover_probability", "status",
    "full_cover_level", "topup_units", "shape_flag", "Matches Part A?",
]
focus_stats.append(stats_headers)

focus_ids = sorted({row[1] for row in focus_rows})
if len(focus_ids) != 8:
    raise ValueError("Focus Weeks must contain eight distinct focus SKUs")
focus_by_id = {}
for worksheet_row, data in enumerate(focus_rows, start=2):
    focus_by_id.setdefault(data[1], []).append(worksheet_row)
plan_row_by_id = {row[0]: row for row in plan_rows}

for stats_row, sku_id in enumerate(focus_ids, start=2):
    contiguous_rows = focus_by_id[sku_id]
    first, last = contiguous_rows[0], contiguous_rows[-1]
    if contiguous_rows != list(range(first, last + 1)):
        raise ValueError(f"Focus weeks are not contiguous for sku_id {sku_id}")
    plan_values = plan_row_by_id[sku_id]
    focus_stats.cell(stats_row, 1, sku_id)
    focus_stats.cell(stats_row, 2, plan_values[1])
    focus_stats.cell(stats_row, 3, plan_values[2])
    focus_stats.cell(stats_row, 4, f"=COUNT('Focus Weeks'!$E${first}:$E${last})")
    focus_stats.cell(stats_row, 5, f"=AVERAGE('Focus Weeks'!$E${first}:$E${last})")
    focus_stats.cell(stats_row, 6, f"=MEDIAN('Focus Weeks'!$E${first}:$E${last})")
    focus_stats.cell(stats_row, 7, f"=E{stats_row}-F{stats_row}")
    focus_stats.cell(stats_row, 8, f"=STDEV('Focus Weeks'!$E${first}:$E${last})")
    focus_stats.cell(stats_row, 9, f"=H{stats_row}/SQRT(D{stats_row})")
    focus_stats.cell(stats_row, 10, f"=1.96*I{stats_row}")
    focus_stats.cell(stats_row, 11, f"=E{stats_row}-J{stats_row}")
    focus_stats.cell(stats_row, 12, f"=E{stats_row}+J{stats_row}")
    focus_stats.cell(
        stats_row, 13,
        f"=VLOOKUP(A{stats_row},Plan!$A$2:$H$21,6,FALSE)",
    )
    focus_stats.cell(
        stats_row, 14,
        f"=VLOOKUP(A{stats_row},Plan!$A$2:$H$21,7,FALSE)",
    )
    focus_stats.cell(
        stats_row, 15,
        f"=VLOOKUP(A{stats_row},Plan!$A$2:$H$21,8,FALSE)",
    )
    focus_stats.cell(stats_row, 16, f"=H{stats_row}*M{stats_row}")
    focus_stats.cell(
        stats_row, 17,
        f"=NORM.DIST(O{stats_row},N{stats_row},P{stats_row},TRUE)",
    )
    focus_stats.cell(stats_row, 18, f'=IF(Q{stats_row}>=0.8,"Covered","Top-up needed")')
    focus_stats.cell(stats_row, 19, f"=N{stats_row}+2*P{stats_row}")
    focus_stats.cell(
        stats_row, 20,
        f'=IF(R{stats_row}="Covered",0,ROUND(MAX(0,S{stats_row}-O{stats_row}),0))',
    )
    focus_stats.cell(
        stats_row, 21,
        f'=IF(OR(G{stats_row}>0.5*H{stats_row},G{stats_row}<-0.5*H{stats_row}),"Review","OK")',
    )
    focus_stats.cell(
        stats_row, 22,
        f'=IF(AND(ROUND(E{stats_row},2)=VLOOKUP(A{stats_row},Plan!$A$2:$H$21,5,FALSE),'
        f'D{stats_row}=VLOOKUP(A{stats_row},Plan!$A$2:$H$21,4,FALSE)),"Yes","No")',
    )

style_sheet(focus_stats)
for row_number in range(2, 10):
    for column_number in range(5, 17):
        focus_stats.cell(row_number, column_number).number_format = "0.00"
    focus_stats.cell(row_number, 13).number_format = "0.0000"
    focus_stats.cell(row_number, 17).number_format = "0.00%"
focus_stats.conditional_formatting.add(
    "Q2:Q9",
    CellIsRule(
        operator="lessThan", formula=["0.8"],
        fill=PatternFill("solid", fgColor="F4CCCC"),
    ),
)
focus_stats.conditional_formatting.add(
    "Q2:Q9",
    CellIsRule(
        operator="greaterThanOrEqual", formula=["0.8"],
        fill=PatternFill("solid", fgColor="D9EAD3"),
    ),
)

workbook.calculation.fullCalcOnLoad = True
workbook.calculation.forceFullCalc = True
workbook.calculation.calcMode = "auto"
output = ROOT / "zepto_festive_demand_plan.xlsx"
workbook.save(output)

check = load_workbook(output, data_only=False)
expected_sheets = ["Plan", "Focus Weeks", "Category View", "Focus Stats"]
if check.sheetnames != expected_sheets:
    raise ValueError(f"Workbook sheets are incorrect: {check.sheetnames}")
if check["Focus Stats"]["Q2"].value is None:
    raise ValueError("Risk formulas were not written")
if (
    len(check["Focus Stats"].conditional_formatting) != 1
    or sum(len(check["Focus Stats"].conditional_formatting[key])
           for key in check["Focus Stats"].conditional_formatting) != 2
):
    raise ValueError("Cover-probability conditional formatting is missing")
print(f"Workbook created: {output.name}")
