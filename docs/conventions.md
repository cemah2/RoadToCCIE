# Conventions du workbook

Ces conventions s'appliquent à tous les labs, sauf indication contraire dans l'énoncé. Les connaître te fait gagner du temps : une adresse `10.2.4.4` te dit immédiatement « lien entre R2 et R4, côté R4 ».

## 1. Règles du jeu

Comme dans les workbooks de préparation au CCIE, chaque lab a ses **règles**. Par défaut :

1. **Pas de route statique** sauf si la tâche le demande (ou si elle est déjà dans la configuration initiale).
2. **Ne modifie pas** la configuration initiale, ni les équipements marqués « opérateur », « ISP » ou « utilisateur », sauf demande explicite.
3. **Une tâche n'est terminée que si elle est vérifiée.** Chaque lab donne les commandes de vérification et le résultat attendu.
4. **Sauvegarde** (`write memory`) en fin de lab, et exporte les configurations dans EVE si tu veux les conserver après un *wipe*.
5. **Respecte les noms** (VLAN, ACL, pools, route-maps) donnés dans l'énoncé : en entreprise, comme à l'examen, un nom différent est une erreur.
6. **Simuler une panne de lien dans EVE-NG** : désactive les **deux** extrémités. Un `shutdown` d'un seul côté ne fait pas tomber l'interface d'en face, contrairement à un vrai câble.

## 2. Nommage des équipements

| Préfixe | Rôle |
|---|---|
| `R1`, `R2`… | Routeurs (labs techniques) |
| `SW1`, `SW2`… | Switchs |
| `FW1`… | Pare-feu |
| `SRV1`…, `LNX1`… | Serveurs, postes Linux |
| `PC1`… | Postes clients (VPCS) |
| `ISP`, `ISP1`… | Routeurs opérateur (ne pas modifier) |
| `<SITE>-<RÔLE><n>` | Labs « entreprise » et fil rouge : `LYO-RTR1`, `PAR-CORE1`, `BDX-SW1` |

## 3. Plan d'adressage IPv4

| Usage | Format | Exemple |
|---|---|---|
| Loopback0 d'un routeur n°X | `10.255.0.X/32` | R3 → `10.255.0.3/32` |
| Lien point à point entre Rx et Ry (x < y) | `10.X.Y.0/24`, hôte = n° du routeur | R2–R4 → `10.2.4.0/24`, R2 = `.2`, R4 = `.4` |
| Segment multi-accès entre R1, R2 et R3 | `10.0.123.0/24` | R1 = `.1`, R2 = `.2`, R3 = `.3` |
| LAN derrière le routeur X (labs simples) | `192.168.X.0/24` | LAN de R1 → `192.168.1.0/24` |
| LAN par VLAN (labs de commutation) | `192.168.<VLAN>.0/24` | VLAN 10 → `192.168.10.0/24` |
| Passerelle d'un LAN | `.254` | `192.168.10.254` |
| Équipements d'infrastructure dans un LAN | `.250` à `.253` | SVI de switch, cibles de test |
| Réseau de management hors bande (OOB) | `172.31.0.0/24` | Routeur n°X → `.X`, switch n°X → `.1X` (SW1 = `.11`), serveurs et postes `.200`+ |
| « Internet » et opérateurs | Blocs de documentation : `203.0.113.0/24`, `198.51.100.0/24`, `192.0.2.0/24` | Lien opérateur `203.0.113.0/30` |
| Fil rouge NetCorp | `10.<site>.<VLAN>.0/24`, loopbacks `10.<site>.255.X/32` | Lyon VLAN 20 → `10.1.20.0/24` |

> Sur les liens point à point, on utilise un /24 dans les labs pour la lisibilité. En production, on utiliserait un /30 ou un /31 : certains labs le font volontairement.

## 4. Plan d'adressage IPv6

| Usage | Format | Exemple |
|---|---|---|
| Loopback0 du routeur X | `2001:db8:ffff::X/128` | R2 → `2001:db8:ffff::2/128` |
| Lien entre Rx et Ry | `2001:db8:XY::/64`, identifiant = n° du routeur | R2–R3 → `2001:db8:23::2` et `::3` |
| LAN derrière le routeur X | `2001:db8:X00::/64` | LAN de R1 → `2001:db8:100::/64` |
| Link-local manuelle | `FE80::X` sur toutes les interfaces du routeur X | R3 → `FE80::3` |
| « Internet » | `2001:db8:cafe::/64` | |

Tout le workbook utilise le préfixe de documentation `2001:db8::/32` (RFC 3849).

## 5. VLAN standards

| VLAN | Nom | Usage |
|---|---|---|
| 10, 20, 30… | Selon l'énoncé (COMPTA, RH, ADMIN, USERS…) | Postes et serveurs |
| 40 | VOIX | Téléphonie IP |
| 99 | MGMT | Management des équipements |
| 666 | PARKING | Ports inutilisés (désactivés) |
| 999 | NATIF | VLAN natif des trunks, aucun hôte |

Dans le fil rouge NetCorp : 10 ADMIN, 20 USERS, 30 SERVEURS, 40 VOIX (à partir de NC.02).

## 6. Numéros d'AS, processus et identifiants

| Élément | Convention |
|---|---|
| ASN privés de l'entreprise | 65000 à 65099 (NetCorp = 65001) |
| ASN des opérateurs | 64496 à 64511 (plage de documentation) |
| Processus OSPF | 1 |
| EIGRP | AS 100 (nommé : `NETCORP`) |
| Router-ID (OSPF, EIGRP, BGP) | Adresse de la Loopback0 |

## 7. Identifiants de lab

Par défaut : utilisateur `admin`, mot de passe et enable secret indiqués dans l'énoncé (`Cisco!Lab` dans les labs techniques, `NetCorp!2026` dans le fil rouge). **Ce sont des mots de passe de lab** : ne les réutilise jamais ailleurs.

## 8. Syntaxe IOS XE : les formes retenues

Les solutions utilisent la syntaxe d'IOS XE 17.x, celle des images IOL et Catalyst 8000V des labs, et celle attendue aux examens. Quand deux formes existent, le workbook retient la moderne ; l'ancienne n'apparaît que pour être reconnue (dans un état initial à corriger, ou un ticket).

| Sujet | Forme retenue | Forme ancienne (à reconnaître, pas à écrire) |
|---|---|---|
| Secret d'enable et comptes | `enable algorithm-type scrypt secret …`, `username … algorithm-type scrypt secret …` (type 9) | `enable password`, `enable secret` type 5 (MD5), `username … password` (type 0 ou 7) |
| Accès distant | `ip ssh version 2`, `transport input ssh`, `login local` ou AAA ; `ip ssh server algorithm …` pour durcir | Telnet (gardé seulement dans le lab 1.09, où il sert de service à filtrer) |
| Authentification OSPF | `key chain` + `cryptographic-algorithm hmac-sha-256`, `ip ospf authentication key-chain` | `ip ospf authentication message-digest` + `message-digest-key … md5` |
| Authentification EIGRP | mode nommé, `authentication mode hmac-sha-256` | mode classique, `authentication mode md5` |
| Authentification BGP, HSRP, NTP | `neighbor … password` (MD5, seule option sur IOS XE) ; HSRP et NTP avec `key chain` ou `md5` | — |
| IPsec | IKEv2 (`crypto ikev2 …`), VTI ou FlexVPN ; IKEv1 (`crypto isakmp`) seulement dans les labs d'interopérabilité et chez Durand (réseau hérité) | crypto map IKEv1 |
| Images logicielles | `install add file … activate commit` (mode *install*) | `boot system flash:…` (mode *bundle*, qui disparaît après la 17.18) |
| Sauvegardes et copies | `archive` + SCP ou SFTP, `copy … scp:` / `sftp:` | TFTP |
| SNMP | SNMPv3 `authPriv` (SHA, AES) | SNMPv2c `community` (gardé pour illustrer ce qu'on ne fait plus) |
| Syslog et heure | `service timestamps log datetime msec localtime show-timezone`, NTP authentifié | — |
| Journaux de configuration | `archive log config` | — |

## 9. Charte des schémas

Les schémas sont générés automatiquement à partir de `lab.yaml` ([tools/labgen.py](../tools/labgen.py)).

| Élément | Représentation |
|---|---|
| Routeur | Cercle bleu (gris pour un opérateur) |
| Switch | Rectangle turquoise, badge « L3 » pour un switch de niveau 3 |
| Pare-feu | Mur de briques rouge |
| Serveur / Linux | Tour gris foncé / marron |
| PC | Écran |
| Trait gris | Lien d'accès |
| Trait bleu épais | Trunk 802.1Q |
| Trait anthracite | Lien routé (L3) |
| Pointillés orange | Lien WAN / opérateur |
| Pointillés violets | Management hors bande |
| Pointillés gris clair | Lien désactivé |
| Ellipse autour de liens | EtherChannel |
| Bulle jaune au milieu d'un lien | Sous-réseau, VLAN ou remarque |
| Texte bleu près d'une interface | Partie hôte de l'adresse (`.1`) |
| Zone en pointillés colorée | Groupe logique (zone OSPF, site, inside/outside…) |
