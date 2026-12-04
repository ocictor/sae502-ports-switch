# Affiche le contenu du fichier Excel d'un local dans le terminal
# usage : python3 outils/voir_excel.py Z1-L2
import sys
from openpyxl import load_workbook

local = sys.argv[1] if len(sys.argv) > 1 else "Z1-L2"
classeur = load_workbook(f"excel/{local}.xlsx")
for feuille in classeur.worksheets:
    print(f"\n=== {feuille.title} ===")
    for ligne in feuille.iter_rows(values_only=True):
        print(" | ".join("" if v is None else str(v) for v in ligne))
