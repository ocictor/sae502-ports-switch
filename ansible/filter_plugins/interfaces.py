# Filtre Ansible : normalise les noms d'interfaces pour pouvoir comparer
# ce qui est ecrit dans l'Excel avec les ports du switch.
import re

# types qu'on accepte devant le numero (en minuscules)
TYPES_CUIVRE = {"", "port", "p", "et", "eth", "ethernet",
                "gi", "gig", "gigabitethernet", "fa", "fastethernet"}
TYPES_10G = {"te", "ten", "tengigabitethernet"}

MOTIF = re.compile(r"^(?P<type>[a-z]*)\s*(?P<num>\d+(?:/\d+){0,2})$")


def normaliser_interface(nom):
    """Renvoie membre/module/port (ex : 1/0/14), ou None si illisible."""
    if nom is None:
        return None
    texte = str(nom).strip().lower()
    resultat = MOTIF.match(texte)
    if not resultat:
        return None

    type_port = resultat.group("type")
    if type_port in TYPES_10G:
        prefixe = "te"
    elif type_port in TYPES_CUIVRE:
        prefixe = ""
    else:
        return None

    nums = [int(n) for n in resultat.group("num").split("/")]
    if len(nums) == 1:      # port 14, Et14
        membre, module, port = 1, 0, nums[0]
    elif len(nums) == 2:    # Fa0/14
        membre, module, port = 1, nums[0], nums[1]
    else:                   # Gi1/0/14, Gi2/0/14
        membre, module, port = nums

    return f"{prefixe}{membre}/{module}/{port}"


class FilterModule:
    def filters(self):
        return {"normaliser_interface": normaliser_interface, "trier_interfaces": trier_interfaces,
                "exclure_interfaces": exclure_interfaces}


def trier_interfaces(liste):
    """Trie des noms de ports dans l'ordre membre/module/port."""
    def cle(nom):
        norme = normaliser_interface(nom) or ""
        chiffres = norme.replace("te", "").split("/")
        return [int(c) for c in chiffres if c.isdigit()] or [9999]
    return sorted(liste, key=cle)


def exclure_interfaces(liste, a_exclure):
    """Retire de la liste les ports deja notes ailleurs, quel que soit leur format d'ecriture."""
    exclus = {normaliser_interface(i) for i in a_exclure}
    return [p for p in liste if normaliser_interface(p) not in exclus]
