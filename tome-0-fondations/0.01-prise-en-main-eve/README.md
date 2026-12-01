# Lab 0.01 · Prise en main d'EVE-NG et réseau de management

| | |
|---|---|
| **Niveau** | ★☆☆☆☆ |
| **Durée estimée** | 1 h 30 |
| **Blueprint** | CCNA v2.0 : 1.2 (hyperviseurs, machines virtuelles, conteneurs) |
| **Prérequis** | EVE-NG Pro installé, images préparées ([docs/installation-eve.md](../../docs/installation-eve.md)) |
| **Technologies** | EVE-NG (nœuds IOL, QEMU, VPCS), consoles, cycle de vie des configurations, export et import, réseau de management hors bande (OOB), première configuration IOS-XE et Linux |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : EVE-NG (nœuds IOL, QEMU, VPCS) · consoles · cycle de vie des configurations · export et import · réseau de management hors bande (OOB) · première configuration IOS-XE et Linux
> - **Points du blueprint** : CCNA v2.0 : 1.2 (hyperviseurs, machines virtuelles, conteneurs)
> - **Avant de commencer** : EVE-NG Pro installé, images préparées ([docs/installation-eve.md](../../docs/installation-eve.md))
> - **Au programme** : 12 tâches, 6 tests de validation, 3 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 30 min · P2 ≈ 20 min · P3 ≈ 30 min · P4 ≈ 10 min (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [Linux, Wireshark et virtualisation](../../docs/fiches/outils.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Avant de construire des réseaux, il faut maîtriser l'outil qui va les héberger. Dans ce lab, tu apprends à piloter EVE-NG au quotidien : importer un lab, démarrer des nœuds, ouvrir leurs consoles, comprendre où leurs configurations sont stockées et comment ne pas les perdre. Tu mets aussi en place un **réseau de management hors bande** (OOB), une pratique d'entreprise que l'on retrouvera dans tout le workbook.

## Objectifs

- Importer, ouvrir, démarrer et arrêter un lab.
- Identifier le type de chaque nœud (IOL, QEMU, VPCS, Docker) et ses ressources.
- Maîtriser le cycle de vie d'une configuration dans EVE : NVRAM, *wipe*, export, configuration de démarrage.
- Configurer des adresses IP sur un routeur IOS-XE, une SVI de switch et un poste Linux.
- Comprendre à quoi sert un réseau de management hors bande.
- Situer EVE-NG dans les notions d'hyperviseur, de VM et de conteneur.

## Topologie

![Topologie du lab 0.01](topology.svg)

<!-- labgen:resources:start -->
**4 nœuds** : 2 × Routeur IOL-XE 17.15, 1 × Switch IOL-L2-XE 17.15, 1 × Linux Lubuntu 20.04 (bureau)  
**RAM estimée** : ~3.2 Go · Fichier EVE : [`eve/Lab-0-01-Prise-en-main-EVE.zip`](eve/Lab-0-01-Prise-en-main-EVE.zip)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **R1** | Ethernet0/0 | `10.1.2.1/24` | R2 e0/0 |
| **R1** | Ethernet0/3 | `172.31.0.1/24` | OOB (réseau) |
| **R2** | Ethernet0/0 | `10.1.2.2/24` | R1 e0/0 |
| **R2** | Ethernet0/3 | `172.31.0.2/24` | OOB (réseau) |
| **SW1** | Ethernet0/3 | - | OOB (réseau) |
| **SW1** | Vlan99 | `172.31.0.11/24` | Management (VLAN 99) |
| **LNX1** | e0 | `172.31.0.200/24` | OOB (réseau) |
<!-- labgen:addressing:end -->

## Mise en place

1. Télécharge le dossier du lab (ou clone le dépôt) sur ton poste.
2. Dans EVE-NG : **Import** (icône de flèche dans le gestionnaire de fichiers), choisis `eve/Lab-0-01-Prise-en-main-EVE.zip`, puis ouvre le lab.
3. Le nœud LNX1 utilise l'image `linux-lubuntu-20.04` déjà présente sur ton serveur.

## Règles

- Tu travailles seul sur ton serveur, mais prends dès maintenant de bonnes habitudes : documente ce que tu fais et ne laisse pas de nœuds allumés inutilement.

## Tâches

### Partie 1 : découvrir EVE-NG

**Tâche 1.** Ouvre le lab sans démarrer les nœuds. Fais un clic droit sur R1, puis **Edit** : relève le *template*, l'*image*, la RAM et le nombre d'interfaces. Fais de même pour LNX1. Quelle différence de nature y a-t-il entre ces deux nœuds ?

**Tâche 2.** Démarre tous les nœuds (**More actions › Start all nodes**). Ouvre la page d'état du système (**System › System status**) : combien de RAM et de CPU le lab consomme-t-il ?

**Tâche 3.** Ouvre la console de R1. Selon ton mode de connexion à EVE, elle s'ouvre dans ton client telnet (mode natif) ou dans le navigateur (mode HTML5). Ouvre aussi la console de LNX1 : quel protocole utilise-t-elle ?

**Tâche 4.** Sur R1, relève la version d'IOS-XE (`show version`) et l'état des interfaces (`show ip interface brief`). Pourquoi les interfaces s'appellent-elles `Ethernet0/0`, `Ethernet0/1`… ?

### Partie 2 : configurer le réseau de management

**Tâche 5.** Configure les adresses de management d'après le plan :
- R1 et R2 : interface e0/3 ;
- SW1 : crée le VLAN 99, mets e0/3 en accès dans le VLAN 99 et configure l'interface Vlan99 ;
- LNX1 : configure `172.31.0.200/24` de façon persistante.

Depuis LNX1, pingue R1, R2 et SW1.

**Tâche 6.** Configure le lien de données R1–R2 (`10.1.2.0/24`) et vérifie le ping. Depuis LNX1, peux-tu pinguer `10.1.2.1` ? Pourquoi ?

**Tâche 7.** Explique en trois phrases l'intérêt d'un réseau de management séparé du réseau de production.

### Partie 3 : ne plus jamais perdre une configuration

**Tâche 8.** Sur R1, ajoute une description à e0/0, puis enregistre (`write memory`). Arrête R1 (**Stop**) puis redémarre-le : la description est-elle toujours là ?

**Tâche 9.** Arrête R1, puis fais un **Wipe** et redémarre-le. Que reste-t-il de ta configuration ? D'où vient la configuration présente au démarrage ?

**Tâche 10.** Reconfigure R1 et enregistre. Puis :
1. exporte sa configuration (**Export CFG** sur le nœud, ou **More actions › Export all CFGs**) ;
2. vérifie dans **Edit** que le nœud démarre sur la configuration exportée (*Startup-config : Exported*) ;
3. fais un nouveau **Wipe** et redémarre : la configuration est-elle restaurée ?

**Tâche 11.** Exporte le lab complet (case à cocher sur le lab dans le gestionnaire de fichiers, puis **Export**). Garde ce zip : c'est ta sauvegarde.

### Partie 4 : virtualisation

**Tâche 12.** Réponds aux questions suivantes :
1. Quel type d'hyperviseur est Proxmox ? Et EVE-NG installé dans une VM Proxmox ?
2. Pourquoi faut-il activer la **virtualisation imbriquée** pour EVE-NG dans Proxmox ?
3. Un nœud IOL, un nœud QEMU, un nœud Docker : lequel est une VM, lequel est un conteneur, lequel est un simple processus Linux ?
4. Pourquoi un nœud IOL consomme-t-il 5 à 10 fois moins de RAM qu'un Catalyst 8000V ?

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **Linux, Wireshark et virtualisation** ([fiche](../../docs/fiches/outils.md))
>   - Dans EVE-NG, un nœud redémarré **perd** sa configuration si tu n'as pas fait `write memory` (startup-config) ; et *Export CFG* ne capture que la startup : les deux étapes sont nécessaires.
>   - Un filtre d'affichage Wireshark (`ip.addr==`) n'est pas un filtre de capture (`host`) : le premier masque, le second ne capture pas ; en dépannage de volume, capture tout puis filtre.
>   - `ip addr add` et `ip route add` sous Linux ne survivent pas au redémarrage ; passe par Netplan/NetworkManager/`/etc/network/interfaces` dès que c'est définitif.
>   - Un conteneur Docker en réseau `bridge` est derrière un NAT : il sort mais n'est joignable qu'avec `-p` ; en `host`, il partage la pile réseau de la VM (et ses ports).
>   - bind9 : un enregistrement modifié sans incrémenter le **serial** de la zone n'est jamais transféré aux secondaires ; et `named-checkzone` avant `rndc reload`.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Vérification | Résultat attendu |
|---|---|
| `ping 172.31.0.1`, `.2`, `.11` depuis LNX1 | Succès |
| `ping 10.1.2.2` depuis R1 | Succès |
| `ping 10.1.2.1` depuis LNX1 | Échec (aucune route : c'est voulu) |
| Tâche 8 | Configuration conservée après Stop/Start |
| Tâche 9 | Après un Wipe, retour à la configuration initiale du lab |
| Tâche 10 | Après Export + Wipe, la configuration exportée est restaurée |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `ping 172.31.0.1`, `.2`, `.11` depuis LNX1 → Succès
> - [ ] `ping 10.1.2.2` depuis R1 → Succès
> - [ ] `ping 10.1.2.1` depuis LNX1 → Échec (aucune route : c'est voulu)
> - [ ] Tâche 8 → Configuration conservée après Stop/Start
> - [ ] Tâche 9 → Après un Wipe, retour à la configuration initiale du lab
> - [ ] Tâche 10 → Après Export + Wipe, la configuration exportée est restaurée
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 3 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : EVE-NG (nœuds IOL, QEMU, VPCS) · consoles · cycle de vie des configurations · export et import · réseau de management hors bande (OOB) · première configuration IOS-XE et Linux.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 5 : adresse persistante sous Lubuntu</summary>

Dans un terminal (QTerminal) :
```
nmcli con show
sudo nmcli con mod "Wired connection 1" ipv4.method manual ipv4.addresses 172.31.0.200/24
sudo nmcli con up "Wired connection 1"
ip addr
```
Le nom de la connexion dépend de l'image : utilise celui que te donne `nmcli con show`.
</details>

<details>
<summary>Tâche 9 : ce que fait réellement un Wipe</summary>

Chaque nœud démarré possède un dossier de travail sur le serveur (`/opt/unetlab/tmp/<pod>/<uuid-du-lab>/<id-du-nœud>/`). On y trouve la NVRAM pour IOL, ou un disque différentiel pour QEMU. **Wipe** supprime ce dossier : le nœud repart de l'image de base et de sa configuration de démarrage.
</details>

## Pour aller plus loin

- Ajoute à LNX1 une seconde interface reliée à un réseau de type **Cloud0** (*Management*) pour lui donner accès à ton réseau local et à Internet. Attention : le nœud est alors joignable depuis ton réseau domestique.
- Explore le dossier `/opt/unetlab/tmp/` en SSH sur le serveur EVE pendant que le lab tourne.

## Questions d'entretien

1. Quelle est la différence entre un hyperviseur de type 1 et de type 2 ?
2. Quelle est la différence entre une VM et un conteneur ?
3. Pourquoi les équipements réseau ont-ils souvent une interface ou un VRF de management dédié ?

## Solution

[SOLUTION.md](SOLUTION.md) et [`configs/solution/`](configs/solution/).
