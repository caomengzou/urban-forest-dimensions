# Build the agreed abstract coding from coder 1's sheet and the completed discussion sheet
# usage: python make_final.py Abstract_coding_Coder1.xlsx Abstract_discussion_completed.xlsx Abstract_coding_Final.xlsx
import sys
import pandas as pd
import openpyxl
DIMS = ['Physical', 'Social', 'Governance']
disc = pd.read_excel(sys.argv[2]).set_index('UT')
wb = openpyxl.load_workbook(sys.argv[1]); ws = wb['Coding']
hdr = [c.value for c in ws[1]]; col = {h: i + 1 for i, h in enumerate(hdr)}
changed = 0
for r in range(2, ws.max_row + 1):
    ut = ws.cell(r, col['UT']).value
    if ut in disc.index:
        for d in DIMS:
            v = disc.loc[ut, f'{d}\nFINAL']
            if v not in ('Yes', 'No'):
                sys.exit(f'No. {disc.loc[ut, "No."]}: FINAL for {d} is empty')
            if ws.cell(r, col[d]).value != v:
                ws.cell(r, col[d], v); changed += 1
wb.save(sys.argv[3])
print(f'{len(disc)} discussed abstracts; {changed} cells changed in coder 1 sheet -> {sys.argv[3]}')
