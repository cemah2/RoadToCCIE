# Lab 1.07 · Services IP : DHCP et relais, DNS, NTP, Syslog

| | |
|---|---|
| **Niveau** | ★★☆☆☆ |
| **Durée estimée** | 2 h |
| **Blueprint** | CCNA v2.0 : 1.7 (DHCPv4 client, serveur et relais), 4.4 (DNS, introduction), 5.6 (Syslog : contenu, niveaux, *facilities*). NTP n'est plus au blueprint, mais tout ingénieur réseau doit savoir le configurer. |
| **Prérequis** | Labs 1.02 et 1.06, Tome 0 (Linux) |
| **Technologies** | Serveur DHCP IOS, plages exclues, options, relais (`ip helper-address`), serveur DNS IOS, résolution de noms, NTP maître et client avec authentification, fuseau horaire, Syslog distant vers rsyslog |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : Serveur DHCP IOS · plages exclues · options · relais (`ip helper-address`) · serveur DNS IOS · résolution de noms · NTP maître et client avec authentification · fuseau horaire · Syslog distant vers rsyslog
> - **Points du blueprint** : CCNA v2.0 : 1.7 (DHCPv4 client, serveur et relais), 4.4 (DNS, introduction), 5.6 (Syslog : contenu, niveaux, *facilities*). NTP n'est plus au blueprint, mais tout ingénieur réseau doit savoir le configurer.
> - **Avant de commencer** : Labs 1.02 et 1.06, Tome 0 (Linux)
> - **Au programme** : 14 tâches, 9 tests de validation, 5 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 45 min · P2 ≈ 25 min · P3 ≈ 15 min · P4 ≈ 35 min (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [Services IP (DHCP, DNS, NTP)](../../docs/fiches/services-ip.md) · [Linux, Wireshark et virtualisation](../../docs/fiches/outils.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Le site a deux VLAN : les utilisateurs (VLAN 10) et un labo de tests (VLAN 20). Aujourd'hui, tout est configuré à la main, les horloges des équipements sont fausses et personne ne lit les journaux. Tu dois automatiser l'adressage des postes, centraliser la résolution de noms, synchroniser les horloges et envoyer tous les journaux vers un serveur Syslog. Contrainte : le VLAN 20 doit recevoir ses adresses du serveur DHCP central (R2), situé sur un autre réseau.

## Objectifs

- Configurer un serveur DHCP IOS avec ses plages exclues et ses options.
- Comprendre et configurer un relais DHCP, et le rôle du champ *giaddr*.
- Dépanner un client DHCP qui n'obtient pas d'adresse.
- Mettre en place un serveur DNS simple et la résolution de noms sur les équipements.
- Synchroniser les horloges par NTP avec authentification, et régler le fuseau horaire.
- Envoyer les journaux vers un serveur rsyslog, et lire un message Syslog.

## Topologie

![Topologie du lab 1.07](topology.svg)

<!-- labgen:resources:start -->
**7 nœuds** : 2 × Routeur IOL-XE 17.15, 1 × Switch IOL-L2-XE 17.15, 1 × Linux Lubuntu 20.04 (bureau), 3 × PC virtuel (VPCS)  
**RAM estimée** : ~3.3 Go · Fichier EVE : [`eve/Lab-1-07-Services-IP.zip`](eve/Lab-1-07-Services-IP.zip)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **R1** | Ethernet0/0 | - | SW1 e0/0 |
| **R1** | Ethernet0/0.10 | `192.168.10.254/24` | Passerelle VLAN 10 UTILISATEURS |
| **R1** | Ethernet0/0.20 | `192.168.20.254/24` | Passerelle VLAN 20 LABO |
| **R1** | Ethernet0/1 | `10.1.2.1/24` | R2 e0/1 |
| **R1** | Loopback0 | `10.255.0.1/32` | Loopback (source Syslog/NTP) |
| **R2** | Ethernet0/1 | `10.1.2.2/24` | R1 e0/1 |
| **R2** | Ethernet0/2 | `192.168.100.254/24` | LNX1 e0 |
| **R2** | Loopback0 | `10.255.0.2/32` | Serveur DNS et NTP |
| **SW1** | Ethernet0/0 | - | R1 e0/0 |
| **SW1** | Ethernet1/0 | - | PC1 eth0 |
| **SW1** | Ethernet1/1 | - | PC2 eth0 |
| **SW1** | Ethernet1/2 | - | PC3 eth0 |
| **SW1** | Vlan10 | `192.168.10.253/24` | Management |
| **LNX1** | e0 | `192.168.100.10/24` | R2 e0/2 |
| **PC1** | eth0 | - | SW1 e1/0 |
| **PC2** | eth0 | - | SW1 e1/1 |
| **PC3** | eth0 | - | SW1 e1/2 |
<!-- labgen:addressing:end -->

| Service | Valeur |
|---|---|
| Domaine DNS | `netcorp.lab` |
| Serveur DNS | `10.255.0.2` (R2) |
| Serveur NTP | `10.255.0.2` (R2), strate 3, clé MD5 n°1 `NtpNetCorp` |
| Serveur Syslog | `192.168.100.10` (LNX1), UDP 514 |
| Plages DHCP | VLAN 10 : .1 à .199, servie par R1. VLAN 20 : .1 à .199, servie par R2. Les adresses .200 à .254 sont réservées à l'infrastructure. |
| Fuseau horaire | CET (UTC+1), heure d'été CEST |

## Mise en place

1. Importe `eve/Lab-1-07-Services-IP.zip` et démarre tous les nœuds.
2. Le routage (OSPF), les VLAN, le trunk et le router-on-a-stick sont en place. Les PC n'ont pas d'adresse.
3. LNX1 démarre sans configuration réseau. Ouvre sa console VNC et connecte-toi avec le compte de ton image Lubuntu.

## Règles

- Aucune adresse ne doit être configurée à la main sur les PC.
- Les routeurs émettent leurs messages NTP et Syslog depuis leur Loopback0.

## Tâches

### Partie 1 : DHCP

**Tâche 1.** Sur R1, crée le pool DHCP du VLAN 10 : passerelle, serveur DNS, domaine, bail d'un jour. Exclus les adresses `.200` à `.254`.

**Tâche 2.** Sur PC1 et PC2, lance `ip dhcp`. Vérifie l'adresse, la passerelle et le DNS reçus (`show ip`), puis les baux sur R1.

**Tâche 3.** Sur R2, crée le pool DHCP du VLAN 20, avec les mêmes options adaptées au VLAN 20. Sur PC3, lance `ip dhcp` : pourquoi n'obtient-il pas d'adresse ?

**Tâche 4.** Configure R1 pour qu'il relaie les requêtes DHCP du VLAN 20 vers R2 (`10.255.0.2`). PC3 doit obtenir une adresse en 192.168.20.0/24. Comment R2 sait-il dans quel pool piocher, alors que la requête lui arrive d'un autre réseau ?

**Tâche 5.** Dépannage : sur R1, exclus par erreur toute la plage du VLAN 10 (`ip dhcp excluded-address 192.168.10.1 192.168.10.254`). Renouvelle l'adresse de PC2 (`ip dhcp -r` ou `clear ip` puis `ip dhcp`). Quel symptôme vois-tu côté PC ? Quelle commande sur R1 aurait permis de comprendre ? Rétablis.

### Partie 2 : DNS

**Tâche 6.** Fais de R2 le serveur DNS de `netcorp.lab`, avec les enregistrements `r1`, `r2`, `sw1` et `syslog` (voir le plan).

**Tâche 7.** Sur R1, active la résolution de noms vers R2. `ping syslog` et `ping r2.netcorp.lab` doivent fonctionner depuis R1. Depuis PC1, essaie `ping syslog.netcorp.lab`.

**Tâche 8.** Pourquoi la configuration initiale contenait-elle `no ip domain lookup` ? Quel inconvénient apparaît dès qu'on la retire, et comment le limiter ?

### Partie 3 : NTP et horloge

**Tâche 9.** Sur tous les équipements, configure le fuseau horaire CET avec passage automatique à l'heure d'été. Sur R2, règle l'horloge à la main, puis fais-en un **maître NTP de strate 3**.

**Tâche 10.** Configure R1 et SW1 comme clients NTP de R2, avec **authentification MD5** (clé 1). Vérifie la synchronisation. Combien de temps faut-il ? Quelle strate R1 annonce-t-il ensuite ?

### Partie 4 : Syslog

**Tâche 11.** Sur LNX1, configure l'adresse `192.168.100.10/24` et la passerelle `192.168.100.254` de façon persistante, puis active la réception Syslog en UDP 514 dans rsyslog.

**Tâche 12.** Configure R1, R2 et SW1 pour envoyer leurs journaux de niveau **informational et plus graves** vers LNX1, avec un horodatage précis à la milliseconde, dans le fuseau local.

**Tâche 13.** Provoque des événements : désactive puis réactive l'interface e1/2 de SW1, et entre puis sors du mode configuration sur R1. Retrouve ces messages sur LNX1. Pour l'un d'eux, identifie la *facility*, la sévérité (nom et numéro), le mnémonique et le texte.

**Tâche 14.** Sauvegarde les configurations.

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
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show ip dhcp binding` (R1) | Les baux de PC1 et PC2 en 192.168.10.x (x < 200) |
| `show ip dhcp binding` (R2) | Le bail de PC3 en 192.168.20.x |
| `show ip` (PC3) | IP 192.168.20.x/24, GATEWAY 192.168.20.254, DNS 10.255.0.2, DOMAIN NAME netcorp.lab |
| `show hosts` (R1) | `syslog.netcorp.lab` résolu en 192.168.100.10 |
| `show ntp associations` (R1) | `*~10.255.0.2 … st 3` (l'astérisque = source de synchronisation) |
| `show ntp status` (R1) | `Clock is synchronized, stratum 4, reference is 10.255.0.2` |
| `show clock` (R1) | L'heure locale avec la mention CET ou CEST |
| `show logging` (R1) | `Logging to 192.168.100.10 (udp port 514 …)`, trap informational |
| `tail -f /var/log/syslog` (LNX1) | Les messages `%LINK-3-UPDOWN`, `%SYS-5-CONFIG_I` des équipements |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show ip dhcp binding` (R1) → Les baux de PC1 et PC2 en 192.168.10.x (x < 200)
> - [ ] `show ip dhcp binding` (R2) → Le bail de PC3 en 192.168.20.x
> - [ ] `show ip` (PC3) → IP 192.168.20.x/24, GATEWAY 192.168.20.254, DNS 10.255.0.2, DOMAIN NAME netcorp.lab
> - [ ] `show hosts` (R1) → `syslog.netcorp.lab` résolu en 192.168.100.10
> - [ ] `show ntp associations` (R1) → `*~10.255.0.2 … st 3` (l'astérisque = source de synchronisation)
> - [ ] `show ntp status` (R1) → `Clock is synchronized, stratum 4, reference is 10.255.0.2`
> - [ ] `show clock` (R1) → L'heure locale avec la mention CET ou CEST
> - [ ] `show logging` (R1) → `Logging to 192.168.100.10 (udp port 514 …)`, trap informational
> - [ ] `tail -f /var/log/syslog` (LNX1) → Les messages `%LINK-3-UPDOWN`, `%SYS-5-CONFIG_I` des équipements
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 5 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : Serveur DHCP IOS · plages exclues · options · relais (`ip helper-address`) · serveur DNS IOS · résolution de noms · NTP maître et client avec authentification · fuseau horaire · Syslog distant vers rsyslog.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 4 : le relais</summary>

`ip helper-address` se configure sur l'interface qui **reçoit** les diffusions des clients, ici `Ethernet0/0.20`. Le relais transforme la diffusion en unicast vers le serveur et inscrit dans le champ *giaddr* l'adresse de cette interface.
</details>

<details>
<summary>Tâche 9 : horloge et heure d'été</summary>

```
clock timezone CET 1 0
clock summer-time CEST recurring last Sun Mar 2:00 last Sun Oct 3:00
```
L'horloge se règle en mode privilégié (pas en configuration) : `clock set 14:30:00 30 Nov 2026`.
</details>

<details>
<summary>Tâche 11 : rsyslog sur Ubuntu</summary>

Dans `/etc/rsyslog.conf`, décommente `module(load="imudp")` et `input(type="imudp" port="514")`, puis `sudo systemctl restart rsyslog`. Pour l'adresse persistante sous NetworkManager : `nmcli con show`, puis `nmcli con mod …`.
</details>

<details>
<summary>Tâche 13 : anatomie d'un message</summary>

`*Nov 30 15:02:11.123 CET: %LINK-3-UPDOWN: Interface Ethernet1/2, changed state to down` : horodatage, puis `%FACILITY-SÉVÉRITÉ-MNÉMONIQUE: texte`.
</details>

## Pour aller plus loin

- Réserve toujours la même adresse à PC2 (liaison manuelle avec `client-identifier` ou `hardware-address`).
- Active le *DHCP snooping* sur SW1 (lab 1.11) et branche un faux serveur DHCP : que se passe-t-il ?
- Configure LNX1 comme client NTP de R2 (`timedatectl`, `systemd-timesyncd`).
- Le lab 1.15 détaille les enregistrements DNS (AAAA, CNAME, MX, NS, PTR) avec un vrai serveur bind9.

## Questions d'entretien

1. Décris les quatre messages d'un échange DHCP (DORA).
2. Pourquoi faut-il un relais DHCP, et que contient le champ *giaddr* ?
3. Que signifie la strate NTP ? Pourquoi authentifier NTP ?
4. Citez les 8 niveaux de sévérité Syslog. Que contient un `logging trap warnings` ?
5. Pourquoi émettre Syslog et NTP depuis une loopback ?

## Solution

[SOLUTION.md](SOLUTION.md) et [`configs/solution/`](configs/solution/).
