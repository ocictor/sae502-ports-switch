# SAÉ 5.02 – Configuration automatique des prises réseau

Dans le cadre de mon alternance, on me demande régulièrement de configurer une prise pour un PC, une imprimante, un téléphone ou une borne Wi-Fi. Je dois trouver un port libre sur le switch, le configurer, puis mettre à jour le fichier Excel du local. C'est assez long, et il arrive souvent que le fichier ne soit plus à jour.

L'objectif de ce projet est d'automatiser tout ça avec Ansible : j'indique le local, la prise et le type d'équipement, et le playbook choisit le port, le configure, sauvegarde la configuration et met à jour le fichier Excel.

Projet réalisé seul, dans le cadre de la SAÉ 5.02 (BUT3 R&T, IUT de Roanne). Les données utilisées (locaux, prises, VLAN) sont fictives.

## Outils utilisés

- une VM Ubuntu Server 24.04 (8 Go de RAM, 4 CPU)
- Docker et containerlab
- des switchs virtuels Arista cEOS : image `cEOS64-lab-4.34.9.2M`, importée sous le tag `arista/ceos:4.34.9.2M`
- Ansible (pas encore en place)

## Lancer les switchs

```bash
sudo containerlab deploy -t lab/sae502.clab.yml
sudo containerlab inspect -t lab/sae502.clab.yml
```

Pour tout arrêter :

```bash
sudo containerlab destroy -t lab/sae502.clab.yml
```

## Organisation

- `main` : la version stable
- `dev` : la branche de développement
- une issue par fonctionnalité, suivie dans le tableau GitHub Projects
- un tag à chaque étape (v0.1, v0.2, v1.0)
