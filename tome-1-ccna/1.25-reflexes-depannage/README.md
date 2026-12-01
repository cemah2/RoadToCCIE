# Lab 1.25 · Réflexes de dépannage : dix mini-pannes en cinq minutes

| | |
|---|---|
| **Niveau** | ★★☆☆☆ |
| **Durée estimée** | 1 h 30 |
| **Blueprint** | CCNA v2.0 : 2.4, 3.3, 4.3, 4.6, 1.7, 5.6 (dépannage transverse) |
| **Prérequis** | Labs 1.01 à 1.22 ; le réseau est celui du lab 1.23, réparé |
| **Technologies** | VLAN et trunks, SVI, relais DHCP, OSPF, NAT/PAT, ACL, routes statiques, pool DHCP, méthode de dépannage |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : VLAN et trunks · SVI · relais DHCP · OSPF · NAT/PAT · ACL · routes statiques · pool DHCP · méthode de dépannage
> - **Points du blueprint** : CCNA v2.0 : 2.4, 3.3, 4.3, 4.6, 1.7, 5.6 (dépannage transverse)
> - **Avant de commencer** : Labs 1.01 à 1.22 ; le réseau est celui du lab 1.23, réparé
> - **Au programme** : 3 tâches, 7 tests de validation, 6 questions d'entretien
> - **Fiches de révision** : [Méthode de dépannage](../../docs/fiches/depannage.md) · [Services IP (DHCP, DNS, NTP)](../../docs/fiches/services-ip.md) · [VLAN et trunks](../../docs/fiches/vlan-trunks.md) · [NAT / PAT](../../docs/fiches/nat.md) · [Adressage et routage statique](../../docs/fiches/routage-statique.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Au lab 1.22 tu as appris la méthode ; au lab 1.23 tu traiteras des tickets qui demandent de la réflexion. Entre les deux, il manque une chose : la **vitesse**. En exploitation, les pannes les plus fréquentes sont banales (un port dans le mauvais VLAN, une SVI éteinte, un relais DHCP oublié) et on attend d'un technicien qu'il les trouve en quelques minutes, sans partir dans tous les sens.

Ce lab entraîne les réflexes : dix pannes simples, une à la fois, sur un réseau que tu connais déjà et qui fonctionne. Pour chacune, **cinq minutes** chronomètre en main, et une question à te poser après : « quelle commande m'aurait donné la réponse en premier ? »

## Objectifs

- Associer chaque **symptôme** à deux ou trois commandes de vérification à passer en premier, sans réfléchir.
- Isoler la couche en cause (accès, VLAN, passerelle, routage, NAT, filtrage, service) en moins de deux minutes.
- Corriger **la cause**, prouver la correction, et nommer le réflexe appris.
- Se mesurer : le temps par panne est un indicateur de progrès ; refais le lab dans un mois.

## Topologie

![Topologie](topology.svg)

<!-- labgen:resources:start -->
**8 nœuds** : 1 × Routeur opérateur (IOL-XE), 1 × Routeur IOL-XE 17.15, 1 × Switch L3 IOL-L2-XE 17.15, 1 × Serveur simulé (IOL-XE), 1 × Switch IOL-L2-XE 17.15, 3 × PC virtuel (VPCS)  
**RAM estimée** : ~3.0 Go · Fichier EVE : [`eve/Lab-1-25-Reflexes.zip`](eve/Lab-1-25-Reflexes.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **ISP** | Ethernet0/1 | `203.0.113.1/30` | R1 e0/1 |
| **ISP** | Loopback1 | `198.51.100.1/24` | Internet (www.example.lab) |
| **ISP** | Loopback2 | `198.51.100.53/32` | DNS de l'opérateur |
| **ISP** | Loopback3 | `198.51.100.123/32` | NTP de l'opérateur |
| **R1** | Ethernet0/0 | `10.1.0.1/30` | SW1 e0/0 |
| **R1** | Ethernet0/1 | `203.0.113.2/30` | ISP e0/1 |
| **R1** | Loopback0 | `10.1.255.1/32` | Loopback, NTP interne |
| **SW1** | Ethernet0/0 | `10.1.0.2/30` | R1 e0/0 |
| **SW1** | Ethernet0/1 | - | SW2 e0/1 |
| **SW1** | Ethernet1/0 | - | SRV1 e0/0 |
| **SW1** | Loopback0 | `10.1.255.2/32` | Loopback |
| **SW1** | Vlan10 | `10.1.10.254/24` | VLAN 10 COMPTA |
| **SW1** | Vlan20 | `10.1.20.254/24` | VLAN 20 RH |
| **SW1** | Vlan30 | `10.1.30.254/24` | VLAN 30 SERVEURS |
| **SW1** | Vlan99 | `10.1.99.254/24` | VLAN 99 MGMT |
| **SRV1** | Ethernet0/0 | `10.1.30.10/24` | SW1 e1/0 |
| **SW2** | Ethernet0/1 | - | SW1 e0/1 |
| **SW2** | Ethernet1/0 | - | PC1 eth0 |
| **SW2** | Ethernet1/1 | - | PC2 eth0 |
| **SW2** | Ethernet1/2 | - | PC3 eth0 |
| **SW2** | Vlan99 | `10.1.99.12/24` | Management |
| **PC1** | eth0 | - | SW2 e1/0 |
| **PC2** | eth0 | - | SW2 e1/1 |
| **PC3** | eth0 | - | SW2 e1/2 |
<!-- labgen:addressing:end -->

## Le réseau tel qu'il fonctionne au départ

C'est le réseau du lab 1.23, **une fois tous les tickets résolus** :

- **SW1** route entre les VLAN 10 (COMPTA), 20 (RH), 30 (SERVEURS) et 99 (MGMT), passerelles en `.254`, et relaie le DHCP vers R1 (`10.1.0.1`).
- **R1** distribue les adresses des VLAN 10 et 20, fait du PAT pour les VLAN 10, 20 et 30, filtre ce qui entre d'Internet (`FROM-INTERNET`) et annonce la route par défaut en OSPF à SW1.
- **SW2** est un switch d'accès (trunk `10,20,99`, natif 999) administrable en `10.1.99.12`.
- **SRV1** (`10.1.30.10`) est le serveur de fichiers. **ISP** fournit Internet (`198.51.100.1`), le DNS (`.53`) et le NTP (`.123`).

## Mise en place

1. Importe `eve/Lab-1-25-Reflexes.zip` et démarre tous les nœuds. Les configurations de départ sont celles du réseau **sain**.
2. `ip dhcp` sur PC1, PC2 et PC3, puis passe les vérifications ci-dessous : tout doit être vert **avant** la première panne. Garde la sortie de `show ip interface brief`, `show ip route` et `show interfaces trunk` sous les yeux : c'est ta référence.
3. Les pannes sont dans [`configs/pannes/`](configs/pannes/README.md), un fichier par panne. Chaque fichier commence par l'équipement où le coller et le **signalement** de l'utilisateur. Ne lis pas la suite du fichier.
4. Prévois un chronomètre et la [fiche de score](#fiche-de-score) ci-dessous (ou le [journal de lab](../../docs/modeles/journal-de-lab.md)).

## Règles du jeu

- **Une panne à la fois.** Colle le fichier sur l'équipement indiqué, lis le signalement, démarre le chronomètre.
- **Cinq minutes.** À la fin du temps, arrête-toi, note où tu en es, puis ouvre l'indice (pas la solution). Si l'indice ne suffit pas, lis la solution, **remets le réseau en état** et passe à la suivante : le but est d'apprendre le réflexe, pas de s'acharner.
- Avant de toucher à quoi que ce soit : **une hypothèse, une commande**. Note la première commande que tu as passée, tu la compareras à celle de la solution.
- Corrige la cause (retire ou remplace la ligne fautive), jamais le symptôme. Prouve la correction par le test qui échouait.
- Dès qu'une panne est corrigée, le réseau est de nouveau sain : la suivante part de là. Si tu doutes, recharge les configurations de `configs/solution/`.

## Les dix pannes

Le tableau ne donne que le signalement : l'équipement en cause et la couche sont à toi de trouver.

| N° | Signalement |
|---|---|
| 01 | « PC1 n'a plus de réseau depuis qu'il a redémarré ce matin. » |
| 02 | « Tout le service RH est coupé. La compta travaille normalement. » |
| 03 | « PC2 a bien une adresse IP, mais ne joint plus rien, même pas sa passerelle. » |
| 04 | « Les postes de la compta qui redémarrent n'obtiennent plus d'adresse. Ceux restés allumés fonctionnent. » |
| 05 | « Plus d'Internet pour tout le site depuis une minute. Le serveur de fichiers répond. » |
| 06 | « Plus d'Internet pour tout le site. Le serveur de fichiers répond. » |
| 07 | « Le ping vers `198.51.100.1` échoue depuis tous les postes, mais le web (`www.example.lab`) fonctionne. On nous dit que c'est forcément le réseau. » |
| 08 | « Plus d'Internet pour tout le site, même depuis le routeur. » |
| 09 | « PC2 n'arrive plus à obtenir d'adresse. Les postes de la compta, si. » |
| 10 | « Le serveur de fichiers SRV1 est injoignable depuis tous les postes. Il est allumé et personne n'y a touché. » |

Les pannes 05, 06 et 08 ont le **même symptôme** pour les utilisateurs : c'est voulu. Le réflexe à construire est la commande qui les distingue.

**Tâche 1.** Passe les dix pannes, dans l'ordre ou au hasard, en remplissant la fiche de score.

**Tâche 2.** Pour chaque panne, écris en une ligne le **réflexe** : « symptôme X → commande Y en premier ». Compare avec le tableau des réflexes de la solution. Les dix lignes vont dans ta [checklist de premier niveau](../1.23-tickets-ccna/README.md#pour-aller-plus-loin) du lab 1.23.

**Tâche 3.** Refais les pannes où tu as dépassé cinq minutes, un autre jour, sans relire la solution. Puis passe à `tools/panne.py` (voir [Pour aller plus loin](#pour-aller-plus-loin)) pour des pannes que tu n'as jamais vues.

## Fiche de score

| Panne | Première commande passée | Temps | Trouvée sans indice | Réflexe noté |
|---|---|---|---|---|
| 01 | | | ☐ | ☐ |
| 02 | | | ☐ | ☐ |
| 03 | | | ☐ | ☐ |
| 04 | | | ☐ | ☐ |
| 05 | | | ☐ | ☐ |
| 06 | | | ☐ | ☐ |
| 07 | | | ☐ | ☐ |
| 08 | | | ☐ | ☐ |
| 09 | | | ☐ | ☐ |
| 10 | | | ☐ | ☐ |

Lecture : **8 pannes ou plus en moins de 5 minutes sans indice**, tu as les réflexes d'un technicien d'exploitation ; **5 à 7**, refais le lab dans deux semaines ; **moins de 5**, reprends les labs 1.01 à 1.09 et 1.22 avant.

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **Méthode de dépannage** ([fiche](../../docs/fiches/depannage.md))
>   - Changer deux choses à la fois : si ça remarche, tu ne sais pas pourquoi ; si ça casse davantage, tu ne sais pas quoi défaire. Une action, une vérification, une note.
>   - Partir de l'hypothèse avant des faits : le ticket dit « le VPN est tombé », la panne est un câble ; commence par `show ip interface brief`, `show cdp neighbors`, `show logging` **avant** toute commande spécifique.
>   - Oublier le chemin de retour : un ping qui échoue se dépanne depuis les **deux** bouts (`traceroute` dans chaque sens) ; la moitié des « routes manquantes » manquent côté destination.
>   - Un `debug` sans `debug condition` ni ACL sur un routeur chargé peut le faire tomber : `terminal monitor`, `logging buffered debugging`, et `undebug all` prêt dans le presse-papiers.
>   - Croire la configuration plutôt que l'état : `show running-config` dit ce qu'on a voulu, `show … neighbor`, `show ip route`, `show interfaces` disent ce qui est. Dépanne l'état.
>   - Ne pas revenir en arrière après une tentative infructueuse : chaque modification de test doit être annulée si elle n'a rien changé, sinon la « solution » finale en contient trois inutiles (et une future panne).
> - **Services IP (DHCP, DNS, NTP)** ([fiche](../../docs/fiches/services-ip.md))
>   - Sans `ip helper-address` sur l'interface **côté clients**, le broadcast DHCP ne traverse pas le routeur ; et le serveur doit avoir une route de retour vers le sous-réseau des clients (l'adresse source du relais est l'interface du routeur).
>   - `ip helper-address` relaie aussi TFTP, DNS, NetBIOS, TACACS, etc. (8 ports UDP) : `no ip forward-protocol udp …` pour limiter.
>   - Le pool DHCP du routeur est choisi par le **sous-réseau de l'interface réceptrice** (ou du relais) : un pool dont le `network` ne correspond à aucune interface ne sert jamais.
>   - NTP met plusieurs minutes à se synchroniser (`show ntp associations` : `*` devant le pair) ; `ntp master` sans source externe est une horloge locale, utile en lab, à stratum 8 par défaut.
> - **VLAN et trunks** ([fiche](../../docs/fiches/vlan-trunks.md))
>   - Un port en `switchport mode dynamic auto` des deux côtés ne formera **jamais** de trunk : au moins un côté doit être `desirable` ou `trunk`. Vérifie avec `show interfaces trunk`, pas seulement `show vlan`.
>   - Le VLAN natif doit être identique aux deux extrémités d'un trunk (`%CDP-4-NATIVE_VLAN_MISMATCH`) ; sinon le trafic non étiqueté change de VLAN en silence.
>   - Un VLAN qui n'existe pas dans la base du switch n'est pas transporté même s'il est autorisé sur le trunk : `show vlan brief` avant `show interfaces trunk`.
>   - `switchport trunk allowed vlan 10` **remplace** la liste ; pour ajouter, c'est `allowed vlan add 10`. Erreur classique qui coupe tous les autres VLAN.
> - **NAT / PAT** ([fiche](../../docs/fiches/nat.md))
>   - Sans `ip nat inside` **et** `ip nat outside` sur les bonnes interfaces, la règle existe mais rien n'est traduit : `show ip nat statistics` montre les interfaces.
>   - L'ACL du NAT décrit le trafic à traduire : avec `permit ip any any`, le trafic entre LAN internes passe aussi par le NAT ; exclure les réseaux internes (`deny`) avant le `permit`.
>   - `ip nat inside source list 1 interface e0/0 overload` : sans `overload`, un seul hôte à la fois sort (NAT dynamique un pour un sur une adresse).
>   - Une traduction en cours bloque la suppression de la règle (`%Dynamic mapping in use`) : `clear ip nat translation *` d'abord.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

Le réseau sain, à vérifier avant la première panne et après la dernière :

| Vérification | Résultat attendu |
|---|---|
| `show ip` sur PC1, PC2 et PC3 | PC1 et PC3 en `10.1.10.x`, PC2 en `10.1.20.x`, passerelle `.254`, DNS `198.51.100.53` |
| Chaque PC : `ping 10.1.30.10`, `ping www.example.lab` | Succès |
| `show ip ospf neighbor` (SW1) | R1 en `FULL` |
| `show ip route 0.0.0.0` (SW1) | `O*E2 0.0.0.0/0 via 10.1.0.1` |
| `show interfaces trunk` (SW2) | `Et0/1` en `trunking`, natif `999`, VLAN autorisés `10,20,99` |
| `show ip nat translations` (R1) pendant un ping de PC1 vers `198.51.100.1` | Une entrée `icmp` avec la source traduite en `203.0.113.2` |
| PC1 : `ping 10.1.99.12` | Succès |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show ip` sur PC1, PC2 et PC3 → PC1 et PC3 en `10.1.10.x`, PC2 en `10.1.20.x`, passerelle `.254`, DNS `198.51.100.53`
> - [ ] Chaque PC : `ping 10.1.30.10`, `ping www.example.lab` → Succès
> - [ ] `show ip ospf neighbor` (SW1) → R1 en `FULL`
> - [ ] `show ip route 0.0.0.0` (SW1) → `O*E2 0.0.0.0/0 via 10.1.0.1`
> - [ ] `show interfaces trunk` (SW2) → `Et0/1` en `trunking`, natif `999`, VLAN autorisés `10,20,99`
> - [ ] `show ip nat translations` (R1) pendant un ping de PC1 vers `198.51.100.1` → Une entrée `icmp` avec la source traduite en `203.0.113.2`
> - [ ] PC1 : `ping 10.1.99.12` → Succès
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : VLAN et trunks · SVI · relais DHCP · OSPF · NAT/PAT · ACL · routes statiques · pool DHCP · méthode de dépannage.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Panne 01</summary>

PC1 n'obtient rien : commence par le port. `show interfaces status` ou `show vlan brief` sur SW2 : dans quel VLAN est `Et1/0` ?
</details>

<details>
<summary>Panne 02</summary>

Tout un VLAN tombe, un seul reste : qu'ont en commun les postes RH ? Leur chemin passe par le trunk. `show interfaces trunk` sur SW2, ligne « VLANs allowed on trunk ».
</details>

<details>
<summary>Panne 03</summary>

Une adresse mais pas de passerelle : la passerelle est une SVI. `show ip interface brief | include Vlan` sur SW1.
</details>

<details>
<summary>Panne 04</summary>

Les baux existants tiennent, les nouveaux échouent : le serveur DHCP n'est pas dans le VLAN. Qui relaie la diffusion ? `show ip interface Vlan10 | include Helper` sur SW1.
</details>

<details>
<summary>Panne 05</summary>

« Depuis une minute » et tout le site : d'où vient la route par défaut de SW1 ? `show ip route 0.0.0.0`, puis `show ip ospf neighbor` et `show ip ospf interface brief` sur R1.
</details>

<details>
<summary>Panne 06</summary>

SW1 a sa route par défaut, R1 pingue Internet, les postes non. Entre les deux : la traduction. `show ip nat translations` et `show ip nat statistics` (interfaces inside/outside) sur R1.
</details>

<details>
<summary>Panne 07</summary>

Le web marche, donc le routage et le NAT marchent. Qu'est-ce qui distingue un ping d'une connexion web au retour ? `show access-lists FROM-INTERNET` sur R1 : quelle ligne compte les `deny` ?
</details>

<details>
<summary>Panne 08</summary>

Même le routeur ne sort pas : `show ip route 0.0.0.0` sur R1. Le prochain saut est-il joignable ? `show ip cef 0.0.0.0/0`, `ping 203.0.113.1`.
</details>

<details>
<summary>Panne 09</summary>

Le relais fonctionne (la compta obtient des adresses) : le problème est dans le serveur, pour un seul pool. `show ip dhcp pool VLAN20-RH` sur R1 : combien d'adresses restent disponibles ? `show ip dhcp server statistics` compte les NAK.
</details>

<details>
<summary>Panne 10</summary>

Les postes atteignent le VLAN 30 mais SRV1 ne répond pas : sa réponse part vers sa passerelle. `show arp` sur SRV1 (`10.1.30.254` incomplet ?), puis `show ip interface brief | include Vlan30` sur SW1 et compare au plan d'adressage.
</details>

## Pour aller plus loin

- **Pannes infinies** : `python3 tools/panne.py tome-1-ccna/1.25-reflexes-depannage` injecte une panne tirée au sort parmi une vingtaine de transformations dans `configs/panne/` (sans te dire laquelle) ; `--reveler` la montre après. Fonctionne sur n'importe quel lab du workbook qui a un dossier `configs/solution/`.
- **À deux** : chacun prépare cinq pannes pour l'autre (une ligne de configuration modifiée, un signalement réaliste). Celui qui dépanne commente à voix haute : c'est l'exercice type de l'entretien technique ([Parcours Métier M.05](../../parcours-metier/m05-entretien-technique/)).
- Les tickets du lab 1.23 reprennent ce réseau avec des pannes qui demandent plus de raisonnement, parfois enchaînées.

## Questions d'entretien

1. Un utilisateur dit « je n'ai plus de réseau ». Quelles sont les trois premières questions que vous lui posez, et pourquoi ?
2. Comment distinguez-vous en une commande un problème de routage d'un problème de NAT sur un routeur de bordure ?
3. Le ping échoue mais le web fonctionne : que concluez-vous, et que répondez-vous à celui qui dit « c'est le réseau » ?
4. Pourquoi une panne de relais DHCP n'est-elle visible qu'au bout de plusieurs heures, voire de plusieurs jours ?
5. Quelle différence de symptôme entre une SVI éteinte et un VLAN retiré d'un trunk ?
6. Que notez-vous dans le ticket une fois la panne corrigée, et pourquoi la « première commande passée » y a-t-elle sa place ?

## Solution

[SOLUTION.md](SOLUTION.md) : pour chaque panne, la cause, la correction, la commande qui donnait la réponse en premier et le réflexe à retenir. Les configurations du réseau sain sont dans [`configs/solution/`](configs/solution/).
