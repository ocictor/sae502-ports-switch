#!/usr/bin/python
# Module Ansible : lit le fichier Excel d'un local technique.
# Renvoie, pour chaque feuille (un switch ou un stack), la liste des lignes
# avec la prise, l'interface, le vlan et les details.
from ansible.module_utils.basic import AnsibleModule


def main():
    module = AnsibleModule(
        argument_spec=dict(fichier=dict(type="path", required=True)),
        supports_check_mode=True,
    )

    try:
        from openpyxl import load_workbook
    except ImportError:
        module.fail_json(msg="la librairie openpyxl n'est pas installee")

    try:
        classeur = load_workbook(module.params["fichier"], read_only=True, data_only=True)
    except FileNotFoundError:
        module.fail_json(msg=f"fichier introuvable : {module.params['fichier']}")

    feuilles = {}
    for feuille in classeur.worksheets:
        lignes = []
        for numero, ligne in enumerate(feuille.iter_rows(min_row=2, values_only=True), start=2):
            prise, interface, vlan, details = (list(ligne) + [None] * 4)[:4]
            if interface is None:
                continue
            lignes.append({
                "ligne": numero,
                "prise": None if prise is None else str(prise).strip(),
                "interface": str(interface).strip(),
                "vlan": vlan,
                "details": details,
            })
        feuilles[feuille.title] = lignes

    module.exit_json(changed=False, feuilles=feuilles)


if __name__ == "__main__":
    main()
