# Lab 4.10 · Sécurité de l'infrastructure en profondeur : couche 2, plan de gestion, CoPP, iACL et uRPF

| | |
|---|---|
| **Niveau** | ★★★★★ |
| **Durée estimée** | 5 h |
| **Blueprint** | CCIE EI v1.1 4.1 (sécurité des équipements : CoPP, AAA), 4.2 (sécurité du réseau : commutation, routeurs, IPv6), ENCOR 5.1, ENARSI 3.1, ENARSI 3.3 |
| **Prérequis** | Labs 1.11, 2.27 à 2.29 |
| **Technologies** | DHCP snooping (ports de confiance, option 82, limitation), Dynamic ARP Inspection et ACL ARP, IP Source Guard et liaisons statiques, port-security, storm-control, AAA local, `scrypt`, SSH v2 restreint, `login block-for`, vues CLI (*parser views*), CoPP, ACL d'infrastructure (iACL), uRPF strict |

## Contexte

Un audit vient de passer sur ce petit site : mots de passe en clair, Telnet ouvert depuis Internet, aucune protection du plan de contrôle. L'équipe a commencé à durcir la couche 2… et plus aucun poste n'obtient d'adresse. Tu reprends le chantier : remettre le service, puis protéger les trois plans de l'infrastructure.

## Règles

- **ISP** sert aussi à simuler des attaques depuis Internet : n'en modifie pas la configuration, mais utilise-le pour tes tests.
- **ATK** est un intrus branché sur un port du VLAN 10 : ne le modifie pas, neutralise-le depuis le réseau.
- **PRN** et **ADMIN** ont des adresses fixes, qui doivent continuer de fonctionner.
- Ne coupe jamais ta propre session : garde une console ouverte sur chaque routeur pendant que tu changes l'accès distant.

## Topologie

![Topologie du lab 4.10](topology.svg)

<!-- labgen:resources:start -->
**8 nœuds** : 1 × Routeur opérateur (IOL-XE), 5 × Routeur IOL-XE 17.15, 1 × Switch IOL-L2-XE 17.15, 1 × PC virtuel (VPCS)  
**RAM estimée** : ~4.1 Go · Fichier EVE : [`eve/Lab-4-10-Securite-Infrastructure.zip`](eve/Lab-4-10-Securite-Infrastructure.zip)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **ISP** | Ethernet0/0 | `198.51.100.1/30` | EDGE e0/0 |
| **ISP** | Loopback1 | `8.8.8.8/24` | Internet |
| **EDGE** | Ethernet0/0 | `198.51.100.2/30` | ISP e0/0 |
| **EDGE** | Ethernet0/1 | `203.0.113.17/30` | CORE e0/0 |
| **EDGE** | Loopback0 | `203.0.113.1/32` | Router-ID, gestion |
| **CORE** | Ethernet0/0 | `203.0.113.18/30` | EDGE e0/1 |
| **CORE** | Ethernet0/1 | - | ACC e0/0 |
| **CORE** | Ethernet0/1.10 | `203.0.113.129/25` | Passerelle VLAN 10 UTILISATEURS |
| **CORE** | Ethernet0/1.99 | `10.99.0.1/24` | Passerelle VLAN 99 ADMINISTRATION |
| **CORE** | Loopback0 | `203.0.113.2/32` | Router-ID, gestion |
| **ACC** | Ethernet0/0 | - | CORE e0/1 |
| **ACC** | Ethernet0/1 | - | PC1 eth0 |
| **ACC** | Ethernet0/2 | - | PRN e0/0 |
| **ACC** | Ethernet0/3 | - | ATK e0/0 |
| **ACC** | Ethernet1/0 | - | ADMIN e0/0 |
| **PC1** | eth0 | - | ACC e0/1 |
| **PRN** | Ethernet0/0 | - | ACC e0/2 |
| **PRN** | Ethernet0/0 | `203.0.113.200/25` | Adresse fixe, MAC 0200.0000.0200 |
| **ATK** | Ethernet0/0 | - | ACC e0/3 |
| **ATK** | Ethernet0/0 | `203.0.113.250/25` | Adresse choisie par l'intrus |
| **ATK** | Loopback0 | `198.18.0.1/32` | Adresse usurpable |
| **ADMIN** | Ethernet0/0 | - | ACC e1/0 |
| **ADMIN** | Ethernet0/0 | `10.99.0.10/24` | Poste d'administration |
<!-- labgen:addressing:end -->

| Élément | Valeur |
|---|---|
| Préfixe public | `203.0.113.0/24` : infrastructure `203.0.113.0/27`, utilisateurs `203.0.113.128/25` (DHCP sur CORE) |
| Administration | VLAN 99, `10.99.0.0/24` (privé, jamais joignable depuis Internet) |
| Comptes | `admin` (niveau 15, `Admin!CCIE2026`), `superviseur` (vue `SUPERVISION`, `Supervision!CCIE2026`), `enable` : `Enable!CCIE2026` |
| CoPP (EDGE) | Routage sans limite ; SSH depuis le VLAN 99 : 128 kb/s ; ICMP : 32 kb/s ; le reste : 64 kb/s |

## Mise en place

Importe `eve/Lab-4-10-Securite-Infrastructure.zip` et démarre tout. Sur PC1 : `ip dhcp` pour redemander une adresse. L'état initial est dans [`configs/initial/`](configs/initial/).

## Tâches

### Partie 1 : la couche 2

**Tâche 1.** PC1 n'obtient pas d'adresse. Montre ce que fait ACC des messages DHCP, et corrige sans désactiver le *snooping*.

**Tâche 2.** PC1 n'a toujours rien. Cette fois, regarde du côté de CORE. Explique le rôle de l'option 82 et pourquoi CORE refuse ces messages. Propose deux corrections et choisis-en une.

**Tâche 3.** PRN (adresse fixe) ne joint plus sa passerelle depuis que DAI est actif. Corrige sans désactiver DAI et sans ouvrir la porte à n'importe qui. Au passage, que sont devenues les tentatives de l'intrus (serveur DHCP pirate, réponses ARP) ?

### Partie 2 : le plan de gestion

**Tâche 4.** Sur EDGE et CORE : comptes locaux et secrets hachés en `scrypt`, AAA local, SSH v2 seulement et uniquement depuis le VLAN 99, déconnexion après 10 minutes d'inactivité, blocage de 2 minutes après 3 échecs en 1 minute. Le compte `superviseur` ne doit pouvoir lancer que `ping`, les `show ip …` et `show interfaces`. Teste depuis ADMIN.

### Partie 3 : le plan de contrôle

**Tâche 5.** Depuis ISP, envoie un flot de `ping` vers `198.51.100.2` (taille 1400, sans délai). Observe l'utilisation du processeur d'EDGE et la session BGP. Mets en place la CoPP du tableau, puis recommence. Pourquoi la classe de routage doit-elle reconnaître les **deux** sens de la session BGP ?

**Tâche 6.** Écris l'ACL d'infrastructure d'EDGE (en entrée de `Ethernet0/0`) : rejet des sources usurpées (notre préfixe, adresses privées et réservées), session BGP autorisée, seulement l'ICMP utile vers l'infrastructure, rien d'autre vers l'infrastructure, transit libre vers les utilisateurs. Teste depuis ISP : `telnet 203.0.113.1`, `ping 203.0.113.1`, `ping 203.0.113.130`.

**Tâche 7.** Depuis ATK, lance `ping 8.8.8.8 source Loopback0` (source usurpée `198.18.0.1`). Où ce trafic est-il arrêté aujourd'hui ? Arrête-le dès son entrée dans le réseau, sans ACL.

### Partie 4 : fermer les accès

**Tâche 8.** Sur les ports d'accès du VLAN 10 : au plus deux adresses MAC, IP Source Guard, DHCP limité à 10 paquets par seconde, diffusion limitée à 5 %. PRN doit continuer de fonctionner. Que peut encore faire ATK ?

**Tâche 9.** *(Papier)* Range chacune des mesures du lab dans le plan qu'elle protège (données, contrôle, gestion). Dans quel ordre un paquet destiné au routeur rencontre-t-il l'iACL, uRPF et la CoPP ? Qu'apporterait la *Management Plane Protection* ?

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show ip dhcp snooping binding` (ACC) | PC1 avec une adresse de `203.0.113.160` et plus |
| `show ip arp inspection statistics vlan 10` (ACC) | Paquets de PRN autorisés par l'ACL, ceux d'ATK rejetés |
| `ssh -l superviseur 10.99.0.1` (ADMIN) puis `configure terminal` | Commande refusée |
| `telnet 203.0.113.1` (ISP) | Refusé par l'iACL |
| `show policy-map control-plane` (EDGE) | Pertes dans la classe ICMP pendant le flot, BGP établi |
| `show ip interface Ethernet0/1.10` (CORE) | Paquets rejetés par la vérification de la source |

## Indices

<details>
<summary>Tâche 2</summary>

Le commutateur ajoute l'option 82 mais ne renseigne pas l'adresse de relais (`giaddr` à 0). Un serveur DHCP IOS considère ce mélange comme suspect.
</details>

<details>
<summary>Tâche 5</summary>

Une session BGP est faite de paquets vers le port 179 **et** de paquets depuis le port 179, selon le côté qui l'a ouverte.
</details>

## Pour aller plus loin

- Ajoute une authentification NTP et une journalisation vers un serveur Syslog dans le VLAN 99.
- Remplace l'iACL par une politique de pare-feu à zones (ZBFW) et compare.
- Active `control-plane host` et `management-interface` (MPP) si ta version le permet.

## Questions d'entretien

1. Que fait le DHCP snooping, et que construit-il pour DAI et IP Source Guard ?
2. Pourquoi l'option 82 pose-t-elle problème avec un serveur DHCP IOS ?
3. Quelle différence entre une iACL et la CoPP ?
4. Comment concevoir les classes d'une politique CoPP ?
5. uRPF strict ou lâche : lequel, où ?
6. Qu'est-ce qu'une vue CLI, et en quoi diffère-t-elle d'un niveau de privilège ?

## Solution

[SOLUTION.md](SOLUTION.md) et [`configs/solution/`](configs/solution/).
