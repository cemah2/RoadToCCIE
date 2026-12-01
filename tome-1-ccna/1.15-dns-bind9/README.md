# Lab 1.15 · Un vrai serveur DNS : bind9

| | |
|---|---|
| **Niveau** | ★★☆☆☆ |
| **Durée estimée** | 2 h 30 |
| **Blueprint** | CCNA v2.0 : 4.4 (DNS), 1.7 (options DHCP) |
| **Prérequis** | Labs 0.04, 1.07 et 1.10 (préparation d'un serveur Linux) |
| **Technologies** | bind9, zone directe et zones inverses, enregistrements SOA, NS, A, CNAME, MX, PTR, numéro de série, TTL, serveur récursif et ACL, `dig` et `nslookup`, IOS client DNS, DHCP qui distribue le DNS |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : bind9 · zone directe et zones inverses · enregistrements SOA · NS · A · CNAME · MX · PTR · numéro de série · TTL · serveur récursif et ACL · `dig` et `nslookup` · IOS client DNS · DHCP qui distribue le DNS
> - **Points du blueprint** : CCNA v2.0 : 4.4 (DNS), 1.7 (options DHCP)
> - **Avant de commencer** : Labs 0.04, 1.07 et 1.10 (préparation d'un serveur Linux)
> - **Au programme** : 10 tâches, 8 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 30 min · P2 ≈ 45 min · P3 ≈ 45 min · P4 ≈ 30 min (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [Services IP (DHCP, DNS, NTP)](../../docs/fiches/services-ip.md) · [Linux, Wireshark et virtualisation](../../docs/fiches/outils.md) · [ACL](../../docs/fiches/acl.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Jusqu'ici, NetCorp utilisait le DNS de l'opérateur et des entrées `ip host` sur les routeurs. Avec l'arrivée d'un intranet et de nouveaux serveurs, il faut un **DNS interne** qui fasse autorité pour le domaine `netcorp.lab` et qui résolve aussi les noms d'Internet pour les postes. Tu vas installer **bind9**, le serveur DNS le plus répandu, et y déclarer les noms de l'entreprise.

## Objectifs

- Comprendre les rôles d'un serveur DNS : autorité et récursion.
- Écrire une zone directe et des zones inverses, et en vérifier la syntaxe.
- Connaître les enregistrements courants (SOA, NS, A, CNAME, MX, PTR) et le rôle du numéro de série et du TTL.
- Interroger un serveur avec `dig` et `nslookup`, et lire une réponse.
- Configurer IOS et les postes (par DHCP) pour utiliser ce DNS.
- Distinguer une panne de résolution d'une panne de connectivité.

## Topologie

![Topologie du lab 1.15](topology.svg)

<!-- labgen:resources:start -->
**5 nœuds** : 1 × Linux Lubuntu 20.04 (bureau), 2 × Routeur IOL-XE 17.15, 1 × PC virtuel (VPCS), 1 × Serveur simulé (IOL-XE)  
**RAM estimée** : ~3.2 Go · Fichier EVE : [`eve/Lab-1-15-DNS-bind9.zip`](eve/Lab-1-15-DNS-bind9.zip)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **DNS1** | e0 | `192.168.100.53/24` | R1 e0/0 |
| **DNS1** | e1 | - | INTERNET (réseau) |
| **R1** | Ethernet0/0 | `192.168.100.254/24` | DNS1 e0 |
| **R1** | Ethernet0/1 | `192.168.1.254/24` | PC1 eth0 |
| **R1** | Ethernet0/2 | `10.1.2.1/24` | R2 e0/2 |
| **R1** | Loopback0 | `10.255.0.1/32` | Router-ID |
| **PC1** | eth0 | - | R1 e0/1 |
| **R2** | Ethernet0/0 | `192.168.2.254/24` | SRV-WEB e0/0 |
| **R2** | Ethernet0/2 | `10.1.2.2/24` | R1 e0/2 |
| **R2** | Loopback0 | `10.255.0.2/32` | Router-ID |
| **SRV-WEB** | Ethernet0/0 | `192.168.2.80/24` | R2 e0/0 |
<!-- labgen:addressing:end -->

| Nom à créer | Type | Valeur |
|---|---|---|
| `dns1.netcorp.lab` | A | 192.168.100.53 |
| `mail.netcorp.lab` | A | 192.168.100.25 (serveur fictif) |
| `r1.netcorp.lab` | A | 192.168.1.254 |
| `r2.netcorp.lab` | A | 10.255.0.2 |
| `intranet.netcorp.lab` | A | 192.168.2.80 |
| `www.netcorp.lab` | CNAME | `intranet.netcorp.lab` |
| `netcorp.lab` | MX | priorité 10, `mail.netcorp.lab` |

## Mise en place

1. Importe `eve/Lab-1-15-DNS-bind9.zip` et démarre tous les nœuds.
2. **DNS1** est relié au lab par `ens3` et à Internet par `ens4` (Cloud0), comme LNX1 au lab 1.10. Prépare son réseau et installe bind9, à la main ou avec le script [`preparation-dns1.sh`](configs/solution/DNS1/preparation-dns1.sh) :
   ```
   wget https://raw.githubusercontent.com/cemah2/RoadToCCIE/main/tome-1-ccna/1.15-dns-bind9/configs/solution/DNS1/preparation-dns1.sh
   bash preparation-dns1.sh
   ```
   Le script ne configure aucune zone : c'est l'objet du lab.
3. R1 et R2 routent entre les trois LAN (OSPF). R1 distribue des adresses sur le LAN de PC1, mais pas encore de DNS. **SRV-WEB** héberge l'intranet (HTTP).
4. Les fichiers de bind9 sont dans `/etc/bind/`. Après chaque modification : vérifie la syntaxe, puis `sudo systemctl reload named`.

## Règles

- Aucune entrée `ip host` sur les routeurs : toute la résolution passe par DNS1.
- Le serveur ne répond qu'aux réseaux internes (`127.0.0.1`, `192.168.0.0/16`, `10.0.0.0/8`) et refuse les transferts de zone.

## Tâches

### Partie 1 : un serveur récursif

**Tâche 1.** Sur DNS1, sans rien configurer d'autre que l'installation, interroge le serveur local : `dig @127.0.0.1 www.cisco.com`. Que contient la section `ANSWER` ? Que signifie le drapeau `ra` ? Refais la requête : pourquoi le temps de réponse (`Query time`) a-t-il changé ?

**Tâche 2.** Dans `named.conf.options`, limite la récursion et les requêtes aux réseaux internes (ACL `reseaux-netcorp`), et interdis les transferts de zone. Vérifie la syntaxe avec `named-checkconf` et recharge.

### Partie 2 : la zone netcorp.lab

**Tâche 3.** Déclare la zone directe `netcorp.lab` dans `named.conf.local`, puis écris son fichier `/etc/bind/db.netcorp.lab` avec le SOA, le NS et les noms du tableau. Vérifie avec `named-checkzone`, recharge, puis interroge chaque nom avec `dig`. Que signifie le drapeau `aa` dans les réponses ?

**Tâche 4.** Crée les zones inverses de `192.168.100.0/24` et `192.168.2.0/24`, avec un PTR pour chaque adresse de ces réseaux qui a un nom. Vérifie avec `dig -x 192.168.2.80`.

**Tâche 5.** Un collègue ajoute la ligne suivante à la fin de la zone directe, puis recharge le serveur :
```
ftp       IN  CNAME  intranet.netcorp.lab
```
Interroge `ftp.netcorp.lab`. Que se passe-t-il ? Corrige l'erreur. Le collègue affirme ensuite qu'en production, son ajout n'apparaîtrait pas sur le serveur DNS secondaire : qu'a-t-il oublié de modifier ?

### Partie 3 : les clients

**Tâche 6.** Sur R1 et R2, active la résolution de noms avec DNS1 comme serveur et `netcorp.lab` comme domaine. Depuis R1, pingue `intranet`, puis `www.cisco.com`. Explique les deux résultats.

**Tâche 7.** Modifie le pool DHCP de R1 pour distribuer le DNS et le domaine aux postes. Sur PC1, renouvelle le bail, puis pingue `intranet.netcorp.lab` et `www.netcorp.lab`.

**Tâche 8.** Depuis R1, ouvre une connexion HTTP vers l'intranet **par son nom** : `telnet www 80`, puis `GET / HTTP/1.0` et deux fois Entrée.

### Partie 4 : comprendre et dépanner

**Tâche 9.** Change l'adresse de `intranet` en `192.168.2.81` dans la zone, sans toucher au numéro de série, et recharge. Que répond DNS1 ? Remets la bonne adresse et incrémente le numéro de série. Que deviendrait le TTL (3 600 s) pour un client qui a interrogé le serveur juste avant la modification ?

**Tâche 10.** Capture le trafic sur le lien DNS1–R1 pendant un `ping intranet` depuis R1 (lab 0.03). Quel protocole et quel port de transport utilise le DNS ? Dans quels cas utilise-t-il l'autre protocole ?

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **Services IP (DHCP, DNS, NTP)** ([fiche](../../docs/fiches/services-ip.md))
>   - Sans `ip helper-address` sur l'interface **côté clients**, le broadcast DHCP ne traverse pas le routeur ; et le serveur doit avoir une route de retour vers le sous-réseau des clients (l'adresse source du relais est l'interface du routeur).
>   - `ip helper-address` relaie aussi TFTP, DNS, NetBIOS, TACACS, etc. (8 ports UDP) : `no ip forward-protocol udp …` pour limiter.
>   - Le pool DHCP du routeur est choisi par le **sous-réseau de l'interface réceptrice** (ou du relais) : un pool dont le `network` ne correspond à aucune interface ne sert jamais.
>   - NTP met plusieurs minutes à se synchroniser (`show ntp associations` : `*` devant le pair) ; `ntp master` sans source externe est une horloge locale, utile en lab, à stratum 8 par défaut.
>   - Les horodatages Syslog sont faux sans `service timestamps log datetime msec localtime show-timezone` et une horloge juste ; et `logging trap` fixe le niveau envoyé au serveur, pas celui de la console.
>   - `ip domain-lookup` activé + pas de serveur DNS = chaque faute de frappe en CLI bloque 30 s : `no ip domain-lookup` en lab, ou `ip name-server` correct.
> - **Linux, Wireshark et virtualisation** ([fiche](../../docs/fiches/outils.md))
>   - Dans EVE-NG, un nœud redémarré **perd** sa configuration si tu n'as pas fait `write memory` (startup-config) ; et *Export CFG* ne capture que la startup : les deux étapes sont nécessaires.
>   - Un filtre d'affichage Wireshark (`ip.addr==`) n'est pas un filtre de capture (`host`) : le premier masque, le second ne capture pas ; en dépannage de volume, capture tout puis filtre.
>   - `ip addr add` et `ip route add` sous Linux ne survivent pas au redémarrage ; passe par Netplan/NetworkManager/`/etc/network/interfaces` dès que c'est définitif.
>   - Un conteneur Docker en réseau `bridge` est derrière un NAT : il sort mais n'est joignable qu'avec `-p` ; en `host`, il partage la pile réseau de la VM (et ses ports).
> - **ACL** ([fiche](../../docs/fiches/acl.md))
>   - Le `deny ip any any` implicite bloque aussi les protocoles de routage et le management : commence toute ACL d'interface par ce qu'il **faut** laisser passer (OSPF, HSRP, SSH depuis l'admin).
>   - Une ACL étendue se place près de la **source**, une standard près de la destination ; une ACL `in` ne filtre pas le trafic émis par le routeur lui-même.
>   - Ordre des lignes : la première correspondance gagne ; `show access-lists` affiche les compteurs par ligne, c'est le meilleur outil de dépannage. Ajouter une ligne sans numéro de séquence la met **à la fin**.
>   - Le masque inversé : `0.0.0.255` = /24 ; `host 10.1.1.1` = `10.1.1.1 0.0.0.0` ; un masque discontinu est légal mais à proscrire.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `named-checkconf` | Aucune sortie (pas d'erreur) |
| `named-checkzone netcorp.lab /etc/bind/db.netcorp.lab` | `loaded serial 2026120102`, `OK` |
| `dig @192.168.100.53 www.netcorp.lab` | Un CNAME vers `intranet.netcorp.lab`, puis le A `192.168.2.80`, drapeau `aa` |
| `dig @192.168.100.53 netcorp.lab MX` | `10 mail.netcorp.lab.` |
| `dig -x 192.168.2.80` | `intranet.netcorp.lab.` |
| `dig @192.168.100.53 netcorp.lab AXFR` | `Transfer failed.` |
| `ping intranet` sur R1 | `Translating "intranet"...domain server (192.168.100.53) [OK]`, puis succès |
| `ping www.netcorp.lab` sur PC1 | Résolu en `192.168.2.80`, succès |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `named-checkconf` → Aucune sortie (pas d'erreur)
> - [ ] `named-checkzone netcorp.lab /etc/bind/db.netcorp.lab` → `loaded serial 2026120102`, `OK`
> - [ ] `dig @192.168.100.53 www.netcorp.lab` → Un CNAME vers `intranet.netcorp.lab`, puis le A `192.168.2.80`, drapeau `aa`
> - [ ] `dig @192.168.100.53 netcorp.lab MX` → `10 mail.netcorp.lab.`
> - [ ] `dig -x 192.168.2.80` → `intranet.netcorp.lab.`
> - [ ] `dig @192.168.100.53 netcorp.lab AXFR` → `Transfer failed.`
> - [ ] `ping intranet` sur R1 → `Translating "intranet"...domain server (192.168.100.53) [OK]`, puis succès
> - [ ] `ping www.netcorp.lab` sur PC1 → Résolu en `192.168.2.80`, succès
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : bind9 · zone directe et zones inverses · enregistrements SOA · NS · A · CNAME · MX · PTR · numéro de série · TTL · serveur récursif et ACL · `dig` et `nslookup` · IOS client DNS · DHCP qui distribue le DNS.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 3 : structure d'un fichier de zone</summary>

```
$TTL 3600
@  IN  SOA  dns1.netcorp.lab. admin.netcorp.lab. ( <série> <refresh> <retry> <expire> <ttl-négatif> )
@  IN  NS   dns1.netcorp.lab.
dns1  IN  A  192.168.100.53
```
`@` désigne le nom de la zone. Un nom **sans point final** est relatif : la zone y est ajoutée. Dans le SOA, `admin.netcorp.lab.` correspond à l'adresse `admin@netcorp.lab`.
</details>

<details>
<summary>Tâche 4 : nom d'une zone inverse</summary>

On écrit les octets du réseau à l'envers, suivis de `in-addr.arpa` : `192.168.100.0/24` devient `100.168.192.in-addr.arpa`. Dans le fichier, `53 IN PTR dns1.netcorp.lab.` décrit l'adresse `192.168.100.53`.
</details>

<details>
<summary>Tâche 6 : les trois commandes IOS</summary>

`ip domain lookup` (active la résolution, désactivée dans nos configurations de base), `ip name-server`, `ip domain name`.
</details>

## Pour aller plus loin

- Ajoute un **DNS secondaire** (un second Lubuntu) qui reçoit la zone par transfert (`type slave`) : observe le rôle du numéro de série et de `allow-transfer`.
- Ajoute les enregistrements **AAAA** de la maquette IPv6 du lab 1.12.
- Configure des **redirecteurs** (`forwarders`) vers le DNS de l'opérateur plutôt qu'une récursion complète. Avantages et inconvénients ?
- Mesure l'effet du cache : `dig` deux fois de suite sur un nom d'Internet, puis `sudo rndc flush`.

## Questions d'entretien

1. Quelle est la différence entre un serveur DNS faisant autorité et un serveur récursif ?
2. À quoi servent les enregistrements SOA, NS, A, AAAA, CNAME, MX et PTR ?
3. Que se passe-t-il si on oublie d'incrémenter le numéro de série ?
4. Quel port et quel protocole le DNS utilise-t-il ?
5. Un utilisateur dit « Internet ne marche pas ». Comment déterminer en deux commandes s'il s'agit d'un problème de DNS ?
6. Pourquoi ne faut-il pas laisser un serveur récursif ouvert à tout Internet ?

## Solution

[SOLUTION.md](SOLUTION.md), les fichiers de [DNS1](configs/solution/DNS1/) et les configurations de [R1](configs/solution/R1.cfg) et [R2](configs/solution/R2.cfg).
