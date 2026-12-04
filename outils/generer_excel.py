# Genere le fichier Excel fictif du local Z1-L2.
# Les interfaces sont ecrites de plusieurs facons, comme dans les vrais
# fichiers, pour tester la normalisation.
from openpyxl import Workbook

ENTETE = ["prise", "interface", "vlan", "details"]

FEUILLES = {
    "Z1-L2-1": [
        ["HN.A.2.101", "port 1", 10, "PC accueil"],
        ["HN.A.2.102", "Et2", 20, "Imprimante secretariat"],
        [None, "Ethernet3", None, None],
        # prise notee ici alors qu'elle n'est plus branchee : doublon a detecter
        ["HN.A.2.105", "port 4", 10, "PC bureau 12 (ancien)"],
        [None, "Gi1/0/5", None, None],
        [None, "port 6", None, None],
        [None, "Et7", None, None],
        [None, "ethernet 8", None, None],
    ],
    "Z1-L2-2": [
        ["HN.A.2.201", "port 1", 10, "PC infirmerie"],
        [None, "Et2", None, None],
        [None, "3", None, None],
        [None, "Gi1/0/4", None, None],
        ["HN.A.2.205", "port 5", 30, "Telephone salle de soins"],
    ],
}

classeur = Workbook()
classeur.remove(classeur.active)
for nom, lignes in FEUILLES.items():
    feuille = classeur.create_sheet(nom)
    feuille.append(ENTETE)
    for ligne in lignes:
        feuille.append(ligne)

classeur.save("excel/Z1-L2.xlsx")
print("excel/Z1-L2.xlsx cree")
