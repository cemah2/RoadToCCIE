# Lab 2.36 · Virtualisation du réseau : LISP et VXLAN

| | |
|---|---|
| **Niveau** | ★★★★☆ |
| **Durée estimée** | 3 h 30 |
| **Blueprint** | ENCOR v1.2 2.3.a (LISP), 2.3.b (VXLAN) ; bases des labs 3.08 à 3.10 et 3.27 |
| **Prérequis** | Lab 2.05 (OSPF), lab 2.35 (architectures) |
| **Technologies** | *Underlay* et *overlay*, LISP (EID, RLOC, xTR, ITR, ETR, Map-Server, Map-Resolver, enregistrement, *map-cache*), VXLAN (VNI, VTEP, interface NVE, réplication en tête de réseau, *flood and learn*), *bridge-domain* et *service instance* sur IOS-XE, MTU de l'*underlay* |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : *Underlay* et *overlay* · LISP (EID, RLOC, xTR, ITR, ETR, Map-Server, Map-Resolver, enregistrement, *map-cache*) · VXLAN (VNI, VTEP, interface NVE, réplication en tête de réseau, *flood and learn*) · *bridge-domain* et *service instance* sur IOS-XE · MTU de l'*underlay*
> - **Points du blueprint** : ENCOR v1.2 2.3.a (LISP), 2.3.b (VXLAN) ; bases des labs 3.08 à 3.10 et 3.27
> - **Avant de commencer** : Lab 2.05 (OSPF), lab 2.35 (architectures)
> - **Au programme** : 11 tâches, 6 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 1 h 55 · P2 ≈ 1 h 35 (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [NX-OS et datacenter](../../docs/fiches/datacenter.md) · [Linux, Wireshark et virtualisation](../../docs/fiches/outils.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

L'atelier de conception du lab 2.35 a montré que SD-Access repose sur **LISP** (plan de contrôle) et **VXLAN** (plan de données). Avant de les voir assemblés dans une *fabric* (Tome 3), tu les découvres séparément, entre deux sites reliés par un *underlay* routé :

- avec **LISP**, les sous-réseaux des deux sites (les EID) ne sont **pas** dans la table de routage de l'*underlay* : un serveur de cartographie indique derrière quel routeur (RLOC) se trouve chaque EID ;
- avec **VXLAN**, un même segment de couche 2 (`10.20.0.0/24`) est étendu entre les deux sites, au-dessus de l'*underlay* routé.

## Objectifs

- Distinguer EID et RLOC, *underlay* et *overlay*.
- Configurer un Map-Server/Map-Resolver et deux xTR, et suivre l'enregistrement et la résolution.
- Étendre un segment L2 avec VXLAN, et lire la table MAC du *bridge-domain*.
- Calculer le surcoût d'encapsulation et ses conséquences sur la MTU.

## Topologie

![Topologie du lab 2.36](topology.svg)

<!-- labgen:resources:start -->
**8 nœuds** : 4 × PC virtuel (VPCS), 3 × Catalyst 8000V 17.9.4a, 1 × Routeur IOL-XE 17.15  
**RAM estimée** : ~12.6 Go · Fichier EVE : [`eve/Lab-2-36-LISP-VXLAN.zip`](eve/Lab-2-36-LISP-VXLAN.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **H1** | eth0 | `10.10.1.10/24` | XTR1 Gi2 |
| **H3** | eth0 | `10.20.0.3/24` | XTR1 Gi3 |
| **XTR1** | GigabitEthernet1 | `192.168.1.1/30` | CORE e0/0 |
| **XTR1** | GigabitEthernet2 | `10.10.1.254/24` | H1 eth0 |
| **XTR1** | GigabitEthernet3 | - | H3 eth0 |
| **XTR1** | Loopback0 | `192.168.255.1/32` | RLOC, source VTEP |
| **CORE** | Ethernet0/0 | `192.168.1.2/30` | XTR1 Gi1 |
| **CORE** | Ethernet0/1 | `192.168.2.2/30` | XTR2 Gi1 |
| **CORE** | Ethernet0/2 | `192.168.3.2/30` | MSMR Gi1 |
| **CORE** | Loopback0 | `192.168.255.254/32` | Router-ID |
| **MSMR** | GigabitEthernet1 | `192.168.3.1/30` | CORE e0/2 |
| **MSMR** | Loopback0 | `192.168.255.3/32` | MS/MR |
| **XTR2** | GigabitEthernet1 | `192.168.2.1/30` | CORE e0/1 |
| **XTR2** | GigabitEthernet2 | `10.10.2.254/24` | H2 eth0 |
| **XTR2** | GigabitEthernet3 | - | H4 eth0 |
| **XTR2** | Loopback0 | `192.168.255.2/32` | RLOC, source VTEP |
| **H2** | eth0 | `10.10.2.10/24` | XTR2 Gi2 |
| **H4** | eth0 | `10.20.0.4/24` | XTR2 Gi3 |
<!-- labgen:addressing:end -->

## Mise en place

1. Importe `eve/Lab-2-36-LISP-VXLAN.zip` et démarre tous les nœuds (trois Catalyst 8000V : cinq minutes).
2. L'*underlay* (OSPF entre les loopbacks et les liens de transit) fonctionne. Les EID `10.10.1.0/24` et `10.10.2.0/24` ne sont annoncés à personne.
3. MTU : les liens entre XTR1, XTR2 et CORE sont réglés à 1 600 octets.

## Règles

| Élément | Valeur |
|---|---|
| Map-Server / Map-Resolver | MSMR, `192.168.255.3` ; sites `SITE-A` (`10.10.1.0/24`) et `SITE-B` (`10.10.2.0/24`), clé `Lisp!2026` |
| xTR | XTR1 et XTR2, RLOC = Loopback0, instance 0, table globale |
| VXLAN | VNI `10100`, *bridge-domain* 100, VTEP = Loopback0, réplication en tête de réseau (pas de multicast) ; ports `Gi3` non étiquetés |

## Tâches

### Partie 1 : LISP

**Tâche 1.** Depuis H1, pingue H2. Sur XTR1, `show ip route 10.10.2.10`. Pourquoi ça ne fonctionne pas ? Ne change rien au routage de l'*underlay*.

**Tâche 2.** Configure MSMR : les deux sites, avec leurs EID et leur clé, puis les fonctions Map-Server et Map-Resolver.

**Tâche 3.** Configure XTR1 et XTR2 : un ensemble de localisateurs (la Loopback0), puis dans l'instance 0 la correspondance EID → localisateurs, et les fonctions ITR (avec le Map-Resolver) et ETR (avec le Map-Server). Vérifie sur MSMR que les deux sites sont enregistrés.

**Tâche 4.** Depuis H1, pingue H2 à nouveau. Que deviennent les premiers paquets ? Lis le *map-cache* de XTR1. La table de routage de XTR1 a-t-elle changé ?

**Tâche 5.** Capture le lien XTR1–CORE pendant un *ping* (capture d'EVE-NG). Repère l'encapsulation LISP : protocole, ports, adresses externes et internes. Quel est le port des messages de contrôle (*Map-Register*, *Map-Request*) ?

**Tâche 6.** *(Papier)* Quels problèmes LISP résout-il (mobilité, multiconnexion, taille des tables de routage) ? Quel est le rôle d'un PxTR ? Où LISP intervient-il dans SD-Access ?

### Partie 2 : VXLAN

**Tâche 7.** Depuis H3 (`10.20.0.3`), pingue H4 (`10.20.0.4`). Pourquoi est-ce impossible aujourd'hui, alors qu'ils sont dans le même sous-réseau ?

**Tâche 8.** Sur XTR1 et XTR2 : crée le *bridge-domain* 100 relié au VNI 10100 et à une *service instance* non étiquetée sur `Gi3`, puis l'interface NVE avec la Loopback0 comme source et l'autre VTEP en réplication en tête de réseau. Vérifie `show nve peers`, `show nve vni` et `show bridge-domain 100`.

**Tâche 9.** Pingue H4 depuis H3. Lis la table MAC du *bridge-domain* sur XTR1 : comment XTR1 a-t-il appris l'adresse MAC de H4 ? Capture le lien XTR1–CORE : repère l'en-tête VXLAN, le VNI et le port UDP.

**Tâche 10.** Remets temporairement la MTU de `Gi1` de XTR1 à 1 500. Depuis H3, pingue H4 avec `ping 10.20.0.4 -l 1472`, puis `-l 1400`. Qu'observes-tu ? Remets 1 600.

**Tâche 11.** *(Papier)* Pourquoi le *flood and learn* passe-t-il mal à l'échelle ? Que remplace BGP EVPN ? Combien de segments VXLAN peut-on créer, contre combien de VLAN ? Qu'est-ce que VXLAN-GPO, utilisé par SD-Access ?

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **NX-OS et datacenter** ([fiche](../../docs/fiches/datacenter.md))
>   - Sur NX-OS, rien n'existe sans `feature …` (`feature ospf`, `feature bgp`, `feature nv overlay`, `feature vn-segment-vlan-based`, `feature interface-vlan`) : la commande « inconnue » est juste une fonctionnalité non activée.
>   - VXLAN : l'interface `nve1` a besoin de `source-interface loopback` **annoncée dans l'IGP**, et la MTU du sous-jacent doit être ≥ 1550 (9216 en pratique) ; le trafic passe sinon pour les petits paquets seulement.
>   - En EVPN, `advertise-pip`/`anycast gateway` : la MAC de passerelle anycast (`fabric forwarding anycast-gateway-mac`) doit être **identique sur tous les leafs**, sinon les hôtes perdent la passerelle en changeant de leaf.
>   - Route de type 5 absente : vérifie `advertise l2vpn evpn` sous la VRF **et** le `vni … l3` associé à la VRF ; le VNI L3 manquant est le cas numéro un.
>   - En *flood and learn* multicast, chaque VNI doit être associé à un groupe (`mcast-group`) et PIM activé sur **tous** les liens de la fabric, y compris les loopbacks ; en *ingress replication*, les pairs sont listés à la main sur chaque VTEP.
>   - LISP : la résolution d'un EID passe par le MS/MR ; sans route vers le RLOC du site distant dans le sous-jacent, la carte est reçue mais le trafic est jeté (`show lisp … map-cache` montre un RLOC *down*).
> - **Linux, Wireshark et virtualisation** ([fiche](../../docs/fiches/outils.md))
>   - Dans EVE-NG, un nœud redémarré **perd** sa configuration si tu n'as pas fait `write memory` (startup-config) ; et *Export CFG* ne capture que la startup : les deux étapes sont nécessaires.
>   - Un filtre d'affichage Wireshark (`ip.addr==`) n'est pas un filtre de capture (`host`) : le premier masque, le second ne capture pas ; en dépannage de volume, capture tout puis filtre.
>   - `ip addr add` et `ip route add` sous Linux ne survivent pas au redémarrage ; passe par Netplan/NetworkManager/`/etc/network/interfaces` dès que c'est définitif.
>   - Un conteneur Docker en réseau `bridge` est derrière un NAT : il sort mais n'est joignable qu'avec `-p` ; en `host`, il partage la pile réseau de la VM (et ses ports).
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show lisp site` (MSMR) | `SITE-A` et `SITE-B` enregistrés (*Up*), avec leur RLOC |
| `show lisp instance-id 0 ipv4 database` (XTR1) | `10.10.1.0/24`, localisateur `192.168.255.1` |
| `show lisp instance-id 0 ipv4 map-cache` (XTR1) | `10.10.2.0/24` via `192.168.255.2` après le *ping* |
| `ping 10.10.2.10` (H1) | Premiers paquets perdus, puis OK |
| `show nve peers` (XTR1) | Pair `192.168.255.2`, VNI 10100, état *UP* |
| `show bridge-domain 100` (XTR1) | Adresse MAC de H4 apprise sur `nve1` |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show lisp site` (MSMR) → `SITE-A` et `SITE-B` enregistrés (*Up*), avec leur RLOC
> - [ ] `show lisp instance-id 0 ipv4 database` (XTR1) → `10.10.1.0/24`, localisateur `192.168.255.1`
> - [ ] `show lisp instance-id 0 ipv4 map-cache` (XTR1) → `10.10.2.0/24` via `192.168.255.2` après le *ping*
> - [ ] `ping 10.10.2.10` (H1) → Premiers paquets perdus, puis OK
> - [ ] `show nve peers` (XTR1) → Pair `192.168.255.2`, VNI 10100, état *UP*
> - [ ] `show bridge-domain 100` (XTR1) → Adresse MAC de H4 apprise sur `nve1`
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : *Underlay* et *overlay* · LISP (EID, RLOC, xTR, ITR, ETR, Map-Server, Map-Resolver, enregistrement, *map-cache*) · VXLAN (VNI, VTEP, interface NVE, réplication en tête de réseau, *flood and learn*) · *bridge-domain* et *service instance* sur IOS-XE · MTU de l'*underlay*.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 1 : où est la route ?</summary>

Il n'y en a pas, et c'est voulu : avec LISP, les EID ne sont jamais dans l'*underlay*. L'ITR doit demander à un Map-Resolver où se trouve la destination.
</details>

<details>
<summary>Tâche 8 : le modèle IOS-XE</summary>

`bridge-domain 100` regroupe `member vni 10100` et `member GigabitEthernet3 service-instance 100`. La *service instance* se crée sur l'interface (`service instance 100 ethernet`, `encapsulation untagged`). L'interface `nve1` déclare `source-interface`, puis `member vni 10100` et `ingress-replication <VTEP distant>`.
</details>

## Pour aller plus loin

- Ajoute un troisième site, et une connexion à l'extérieur de LISP (PxTR).
- Fais migrer H1 du site A au site B (même adresse) avec la mobilité LISP (*dynamic-EID*).
- Remplace la réplication en tête de réseau par un groupe multicast dans l'*underlay* (lab 2.25).
- Le Tome 3 remplace le *flood and learn* par BGP EVPN (labs 3.09 et 3.10).

## Questions d'entretien

1. Que signifient EID et RLOC ?
2. Quels sont les rôles d'un ITR, d'un ETR, d'un Map-Server et d'un Map-Resolver ?
3. Quels ports UDP utilisent LISP et VXLAN ?
4. Qu'est-ce qu'un VNI ? Un VTEP ?
5. Quel est le surcoût de VXLAN ? Que faut-il faire sur l'*underlay* ?
6. Différence entre *flood and learn* et EVPN ?

## Solution

[SOLUTION.md](SOLUTION.md) et les configurations de [XTR1](configs/solution/XTR1.cfg), [XTR2](configs/solution/XTR2.cfg) et [MSMR](configs/solution/MSMR.cfg).
