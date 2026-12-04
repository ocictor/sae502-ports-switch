#!/usr/bin/python
# Module Ansible : met a jour la ligne d'un port dans le fichier Excel du local.
# Colonnes : 1 prise, 2 interface, 3 vlan, 4 details.
from ansible.module_utils.basic import AnsibleModule


def main():
    module = AnsibleModule(
        argument_spec=dict(
            fichier=dict(type="path", required=True),
            feuille=dict(type="str", required=True),
            ligne=dict(type="int"),
            interface=dict(type="str", required=True),
            prise=dict(type="str", required=True),
            vlan=dict(type="int", required=True),
            details=dict(type="str", required=True),
            effacer=dict(type="list", elements="dict", default=[]),
        ),
        supports_check_mode=True,
    )
    p = module.params

    try:
        from openpyxl import load_workbook
    except ImportError:
        module.fail_json(msg="la librairie openpyxl n'est pas installee")

    classeur = load_workbook(p["fichier"])
    if p["feuille"] not in classeur.sheetnames:
        module.fail_json(msg=f"feuille {p['feuille']} absente du fichier")
    feuille = classeur[p["feuille"]]

    changed = False
    ligne = p["ligne"]

    # port absent du fichier : on ajoute une ligne a la fin
    if ligne is None:
        ligne = feuille.max_row + 1
        feuille.cell(row=ligne, column=2).value = p["interface"]
        changed = True

    for colonne, valeur in ((1, p["prise"]), (3, p["vlan"]), (4, p["details"])):
        if feuille.cell(row=ligne, column=colonne).value != valeur:
            feuille.cell(row=ligne, column=colonne).value = valeur
            changed = True

    # anciennes lignes de la meme prise (doublon) : on les vide
    for ancienne in p["effacer"]:
        nom = str(ancienne["switch"]).upper()
        numero = int(ancienne["ligne"])
        if nom == p["feuille"] and numero == ligne:
            continue
        for colonne in (1, 3, 4):
            if classeur[nom].cell(row=numero, column=colonne).value is not None:
                classeur[nom].cell(row=numero, column=colonne).value = None
                changed = True

    if changed and not module.check_mode:
        classeur.save(p["fichier"])

    module.exit_json(changed=changed, ligne=ligne)


if __name__ == "__main__":
    main()
