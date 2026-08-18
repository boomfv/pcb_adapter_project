"""Generate filter BOM as a printable XLSX inventory checklist.

2026-08-05 update: the discrete per-rail LC stage was superseded by
3x pre-made 2A AliExpress LC boards (ORDERED 2026-08-05, listing
1005005534477711). Discrete LC parts (L1-L3, C1a-C3a, 10uF MLCCs, bleed
resistors) removed. Remaining parts are for the cap multipliers (±15V),
fusing/connectors, and the optional CMC front-end. See power_supply.md.
"""
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

wb = Workbook()
ws = wb.active
ws.title = "Power Filter BOM"

# Styles
header_font = Font(name='Calibri', bold=True, size=11, color='FFFFFF')
header_fill = PatternFill(start_color='2F5496', end_color='2F5496', fill_type='solid')
cat_font = Font(name='Calibri', bold=True, size=11, color='1F3864')
cat_fill = PatternFill(start_color='D6E4F0', end_color='D6E4F0', fill_type='solid')
check_fill = PatternFill(start_color='E2EFDA', end_color='E2EFDA', fill_type='solid')
ordered_fill = PatternFill(start_color='FFF2CC', end_color='FFF2CC', fill_type='solid')
alt_fill = PatternFill(start_color='F2F2F2', end_color='F2F2F2', fill_type='solid')
thin_border = Border(
    left=Side(style='thin'), right=Side(style='thin'),
    top=Side(style='thin'), bottom=Side(style='thin')
)

# Column widths
ws.column_dimensions['A'].width = 4   # Got?
ws.column_dimensions['B'].width = 6   # Qty
ws.column_dimensions['C'].width = 10  # Ref
ws.column_dimensions['D'].width = 38  # Part
ws.column_dimensions['E'].width = 16  # Value
ws.column_dimensions['F'].width = 12  # Rail
ws.column_dimensions['G'].width = 14  # Category
ws.column_dimensions['H'].width = 42  # Source

# Headers
headers = ['Got?', 'Qty', 'Ref', 'Part Name', 'Value / Spec', 'Rail', 'Category', 'Source / Search Term']
for col, h in enumerate(headers, 1):
    cell = ws.cell(row=1, column=col, value=h)
    cell.font = header_font
    cell.fill = header_fill
    cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    cell.border = thin_border

# Freeze header row
ws.freeze_panes = 'A2'

# Parts data: (qty, ref, name, value, rail, category, source)
# A source starting with "ORDERED" renders the row highlighted (already purchased).
parts = [
    # Pre-made boards (ordered 2026-08-05)
    ("PRE-MADE BOARDS", []),
    (3, "—", "LC filter board (2A), pre-made", "DC LC EMI filter module", "ALL", "Pre-made",
     "ORDERED 2026-08-05 — AliExpress 1005005534477711"),

    # Connectors & fusing
    ("CONNECTORS & FUSING", []),
    (1, "—", "GX16-5 connector pair", "5-pin aviation, 5A/pin", "ALL", "Connector", "GX16-5 aviation connector male female"),
    (3, "—", "Fuse holder, PCB mount", "5×20mm", "ALL", "Fusing", "5x20 fuse holder PCB mount"),
    (2, "F1", "Fuse, slow-blow", "2A, 5×20mm", "+5V", "Fusing", "2A slow blow fuse 5x20"),
    (4, "F2,F3", "Fuse, slow-blow", "500mA, 5×20mm", "±15V", "Fusing", "500mA slow blow fuse 5x20"),
    (1, "—", "Barrier strip, 5-position", "15A, 8-10mm pitch", "ALL", "Connector", "5 position barrier strip 15A"),

    # Capacitors — for the cap multipliers only (rail LC handled by pre-made boards)
    ("CAPACITORS — cap multiplier", []),
    (2, "C4,C6", "Al electrolytic", "10µF / 50V", "±15V", "Capacitor", "10uF 50V electrolytic capacitor"),
    (2, "C5,C7", "MLCC X7R", "100nF / 50V", "±15V", "Capacitor", "100nF 50V ceramic capacitor X7R"),

    # Resistors
    ("RESISTORS", []),
    (5, "R4,R5", "Metal film resistor", "100Ω, 0.25W", "±15V", "Resistor", "100 ohm 1/4W metal film resistor"),

    # Semiconductors
    ("SEMICONDUCTORS", []),
    (1, "Q1", "NPN power transistor", "TIP31C, TO-220", "+15V", "Transistor", "TIP31C transistor TO-220"),
    (1, "Q2", "PNP power transistor", "TIP32C, TO-220", "-15V", "Transistor", "TIP32C transistor TO-220"),

    # Optional common-mode front-end
    ("OPTIONAL — COMMON-MODE FRONT-END", []),
    (1, "CMC", "Common-mode choke", "2× 3.3mH, ≥2A", "±15V", "Optional", "3.3mH common mode choke 2A"),
    (2, "Cy1,Cy2", "Y1 safety capacitor", "2.2nF, 250VAC", "±15V", "Optional", "2.2nF Y1 capacitor 250VAC"),

    # Heatsinking & hardware
    ("HEATSINKING & HARDWARE", []),
    (2, "—", "TO-220 clip-on heatsink", "~20°C/W", "±15V", "Hardware", "TO-220 heatsink clip"),
    (2, "—", "TO-220 mica insulator kit", "Pad + plastic bush", "±15V", "Hardware", "TO-220 mica insulator kit"),
    (1, "—", "Perfboard", "50×70mm, 2.54mm pitch", "ALL", "Board", "perfboard 50x70mm"),
]

row = 2
for entry in parts:
    if isinstance(entry[0], str):
        # Category header row
        cat_name = entry[0]
        ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=8)
        cell = ws.cell(row=row, column=1, value=cat_name)
        cell.font = cat_font
        cell.fill = cat_fill
        cell.border = thin_border
        for col in range(1, 9):
            ws.cell(row=row, column=col).border = thin_border
            ws.cell(row=row, column=col).fill = cat_fill
        row += 1
    else:
        qty, ref, name, value, rail, cat, source = entry
        ordered = str(source).startswith("ORDERED")
        alt = (row % 2 == 0)
        cells = [
            ('', check_fill),
            (qty, None),
            (ref, None),
            (name, None),
            (value, None),
            (rail, None),
            (cat, None),
            (source, None),
        ]
        for col_idx, (val, fill_override) in enumerate(cells, 1):
            cell = ws.cell(row=row, column=col_idx, value=val)
            cell.border = thin_border
            cell.alignment = Alignment(vertical='center', wrap_text=(col_idx in [4, 5, 8]))
            if col_idx == 1:
                cell.fill = check_fill
                cell.alignment = Alignment(horizontal='center', vertical='center')
            elif ordered:
                cell.fill = ordered_fill
            elif fill_override:
                cell.fill = fill_override
            elif alt:
                cell.fill = alt_fill
        row += 1

# Set print area
ws.print_area = f'A1:H{row - 1}'
ws.page_setup.orientation = 'landscape'
ws.page_setup.fitToWidth = 1
ws.page_setup.fitToHeight = 0
ws.sheet_properties.pageSetUpPr = None

# Legend rows
row += 1
ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=8)
legend = ws.cell(row=row, column=1, value='Got? column: mark with X or check when received. Yellow row = already ordered. Print in landscape.')
legend.font = Font(name='Calibri', italic=True, size=9, color='666666')

row += 1
ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=8)
note = ws.cell(row=row, column=1, value='NOTE: flip the electrolytics on the -15V LC board before installing (reverse-biased otherwise) — see power_supply.md "LC Board Connections".')
note.font = Font(name='Calibri', italic=True, size=9, color='9C0006')

# Save
filepath = r'c:\Users\fv\pcb_adapter_project\filter_bom_checklist.xlsx'
wb.save(filepath)
print(f'Saved: {filepath}')
print(f'{row - 7} line items + category headers')
