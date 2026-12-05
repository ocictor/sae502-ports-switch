# Configuration automatique des ports de switch

Projet réalisé pour la SAÉ 5.02 « Piloter un projet informatique » (BUT R&T, IUT de Roanne).

Dans le cadre de mon alternance, j'ai souvent à brancher un équipement sur une prise murale. Il faut alors retrouver le local technique, chercher un port libre sur le switch, le configurer à la main, puis mettre à jour le fichier Excel du local. Ce projet automatise ces étapes avec Ansible.

Toutes les données du dépôt (prises, locaux, fichiers Excel) sont fictives et le projet tourne sur un labo virtuel.

## Fonctionnement

À partir d'une prise (par exemple `HN.A.2.140`) et d'un type d'équipement (`pc`, `imprimante`, `telephone` ou `wifi`), le playbook `configurer_prise.yml` :

1. retrouve le local technique à partir du nom de la prise ;
2. cherche la prise dans l'Excel du local. Si elle y est déjà notée, il affiche la configuration actuelle du port, le VLAN et les détails de l'Excel, puis demande s'il faut continuer ;
3. choisit un port libre : d'abord un port `shutdown`, sinon un port `notconnect` inactif depuis plus de 90 jours. Les ports qui ont déjà une prise dans l'Excel sont toujours écartés ;
4. affiche la configuration avant / après et demande une confirmation ;
5. sauvegarde la configuration du switch, applique le profil et enregistre ;
6. sauvegarde l'Excel, puis note la prise, le VLAN et le type d'équipement sur la ligne du port.

Le nom des interfaces dans l'Excel n'a pas besoin d'être uniforme : `port 6`, `Et6`, `Gi1/0/6` ou `6` désignent le même port.

### Nommage

| Élément | Format | Exemple |
|---|---|---|
| Prise | `Hx.y.z.www` (site, bâtiment, étage, numéro) | `HN.A.2.140` |
| Local technique | `Zx-Lw` (un local par étage) | `Z1-L2` |
| Switch | `Zx-Lw-y` (numéro du switch dans le local) | `Z1-L2-1` |
| Excel | un fichier par local, une feuille par switch | `excel/Z1-L2.xlsx` |

La correspondance entre étage et local se trouve dans `ansible/vars/locaux.yml`, et les VLAN de chaque type d'équipement dans `ansible/vars/profils.yml`.

## Contenu du dépôt

```
ansible/
  configurer_prise.yml   playbook principal
  verify.yml             vérifie qu'une prise est cohérente entre l'Excel et le switch
  lab.yml                remet les switchs du labo dans leur état de départ
  roles/controle_excel/  recherche des doublons dans l'Excel
  library/               modules lire_excel et ecrire_excel (openpyxl)
  filter_plugins/        normalisation, tri et filtrage des noms d'interfaces
  templates/port.j2      configuration appliquée sur le port
  vars/                  locaux et profils
docker/ansible/          image du conteneur Ansible
lab/sae502.clab.yml      topologie containerlab
outils/                  création et affichage de l'Excel de test
backups/                 sauvegardes des configurations (un exemple est versionné)
```

## Installation

J'utilise une VM Ubuntu Server 24.04 (8 Go de RAM, 4 vCPU), avec Docker et containerlab :

```bash
curl -sL https://containerlab.dev/setup | sudo -E bash -s "all"
```

Les switchs sont des Arista cEOS. L'image n'est pas dans le dépôt : il faut la télécharger sur le site d'Arista (compte gratuit), puis l'importer :

```bash
docker import cEOS64-lab-4.34.9.2M.tar.xz arista/ceos:4.34.9.2M
docker build -t sae502-ansible:1.0 docker/ansible
```

Ansible tourne dans un conteneur du labo. Un alias évite de retaper la commande à chaque fois :

```bash
alias ans='docker exec -it -e PYTHONWARNINGS=ignore -w /projet/ansible clab-sae502-ansible'
```

Le mot de passe des switchs est chiffré avec `ansible-vault` dans `ansible/group_vars/switchs/vault.yml`.

## Utilisation

Démarrer le labo et le remettre dans son état de départ :

```bash
sudo containerlab deploy -t lab/sae502.clab.yml
docker exec -it -w /projet clab-sae502-ansible python3 outils/generer_excel.py
ans ansible-playbook lab.yml --ask-vault-pass
```

Configurer une prise :

```bash
ans ansible-playbook configurer_prise.yml -e "prise=HN.A.2.140 type=wifi" --ask-vault-pass
```

Simuler sans rien modifier, ni sur le switch ni dans l'Excel :

```bash
ans ansible-playbook configurer_prise.yml -e "prise=HN.A.2.140 type=wifi" --check --ask-vault-pass
```

Vérifier une prise et afficher l'Excel :

```bash
ans ansible-playbook verify.yml -e "prise=HN.A.2.140" --ask-vault-pass
docker exec -it -w /projet clab-sae502-ansible python3 outils/voir_excel.py Z1-L2
```

Arrêter le labo :

```bash
sudo containerlab destroy -t lab/sae502.clab.yml --cleanup
```

## Tests

`verify.yml` contrôle qu'une prise apparaît une seule fois dans l'Excel, que son port est actif avec la bonne description et le bon VLAN, et que les ports déjà occupés au départ n'ont pas été modifiés.

| Test | Résultat attendu |
|---|---|
| `lab.yml` lancé deux fois | `changed=0` au second passage |
| Nouvelle prise | port shutdown choisi en priorité, Excel mis à jour, `verify.yml` OK |
| Téléphone | mode `trunk phone`, VLAN voix 30 noté dans l'Excel |
| Prise déjà notée dans l'Excel | affichage du doublon, `n` arrête tout sans rien modifier |
| Réponse `n` à la confirmation | « Configuration annulee, rien n'a ete modifie » |
| Prise mal écrite ou étage inconnu | arrêt avec un message d'erreur |
| Mode `--check` | aucune modification sur le switch ni dans l'Excel |
| Excel incohérent avec le switch (`HN.A.2.105`) | `verify.yml` échoue |
| Port shutdown avec une prise dans l'Excel | port écarté |
| `ansible-lint` | aucune erreur |

## Guide pour le technicien

1. Relever le numéro de la prise sur la plaque murale et le type d'équipement à brancher.
2. Lancer `configurer_prise.yml` avec ces deux informations.
3. Si un doublon s'affiche, la prise est déjà notée sur un autre port. Comparer la config du port et la ligne de l'Excel : si l'ancienne ligne est périmée, répondre `o`, et elle sera effacée. En cas de doute, répondre `n` et vérifier sur place.
4. Relire la configuration proposée et le port choisi, puis répondre `o` pour appliquer.
5. Brasser la prise sur le port indiqué dans le local technique.
6. Si aucun port n'est disponible, le playbook s'arrête sans rien modifier : il faut voir avec l'équipe réseau (ajout d'un switch, libération de ports).

En cas d'erreur, la configuration précédente du switch est dans `backups/<switch>/`, et l'Excel précédent dans `backups/excel/`.

## Limites et perspectives

- **Testé uniquement sur Arista cEOS.** Pour un Cisco 2960-X, il faudrait utiliser la collection `cisco.ios`. Comme `show interfaces status` ne sort pas en JSON sur IOS, il faudrait aussi lire les sorties avec TextFSM (modèles ntc-templates). La durée d'inactivité se lirait dans le champ « Last input » de `show interfaces`.
- Avant chaque configuration, le port est remis à zéro avec `default interface`. C'est ce qui provoque l'avertissement d'idempotence d'`eos_config`, mais c'est voulu.
- Les sauvegardes sont horodatées en UTC (heure du conteneur).
- Pistes d'évolution :
  - libérer une prise (remettre le port en shutdown et vider la ligne de l'Excel) ;
  - produire un rapport des ports libres par local ;
  - lancer `verify.yml` sur toutes les prises d'un local ;
  - ajouter des profils (serveur, caméra) ;
  - remplacer les fichiers Excel par un outil comme NetBox.

## Organisation

- `main` : versions stables, taguées (`v0.1`, `v0.2`, `v0.3`, `v1.0`)
- `dev` : développement, fusionné dans `main` par pull request
- Le suivi des tâches se fait avec les issues GitHub.
