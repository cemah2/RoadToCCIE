# Dossier réseau : cabinet Durand

> Exemple de dossier réseau rempli (solution de la tâche 13 du module M.01), à partir du gabarit [`dossier-reseau.md`](../modeles/dossier-reseau.md). Il décrit le réseau **à la fin du module M.01** : noms et descriptions normalisés, rien d'autre de corrigé.

| | |
|---|---|
| **Version** | 1.0 |
| **Auteur** | Ingénieur réseau (prise de poste) |
| **Validé par** | M. Durand, gérant |
| **Prochaine revue** | Après le raccordement du second opérateur (CHG-2026-014, module M.02), puis chaque année |

## 1. En cas d'urgence

| Question | Réponse |
|---|---|
| Qui appeler pour le réseau ? | L'ingénieur réseau (heures ouvrées) ; pas d'astreinte à ce jour (voir risques) |
| Opérateur principal | ISP1, contrat `FIBRE-PRO 12345`, deux liens : siège (`198.51.100.0/30`) et annexe (`198.51.100.4/30`) ; tickets par l'espace client de l'opérateur |
| Opérateur de secours | Aucun (raccordement prévu : module M.02) |
| Où sont les sauvegardes des configurations ? | **Nulle part** : à mettre en place (module M.04) |
| Où sont les identifiants ? | Dans le coffre-fort de mots de passe du cabinet, entrée « Réseau » ; jamais dans ce document |
| Accès console de secours | Aucun serveur de consoles : il faut se déplacer avec un câble console. Baie du siège au rez-de-chaussée ; SW-ACCUEIL sous le bureau de l'accueil |

**L'annexe n'a plus Internet, par où commencer ?** Depuis ADMIN : `ping 10.20.10.1` (le LAN de l'annexe, à travers le VPN). S'il répond, le VPN et le routeur de l'annexe vivent : l'annexe sort sur Internet **par son propre lien**, regarde `show ip nat translations` et la route par défaut de RTR-ANNEXE, puis le lien ISP1 de l'annexe. S'il ne répond pas, le tunnel est tombé : soit le lien Internet de l'annexe (ticket ISP1, lien `198.51.100.4/30`), soit celui du siège (le VPN passe par les deux).

## 2. Vue d'ensemble

Le cabinet a deux sites. Le **siège** (deux étages) concentre le cœur de réseau : un switch de niveau 3 porte les passerelles des quatre VLAN et le DHCP, derrière un routeur qui fait le NAT vers Internet. L'**annexe** n'a qu'un routeur, qui sort sur Internet par son propre lien et rejoint le siège par un tunnel GRE chiffré par IPsec. Le routage interne est entièrement statique.

### Schéma physique (couches 1 et 2)

![Schéma physique du cabinet Durand](topology.svg)

Le lien vers ISP2 qui figure sur le schéma n'est pas encore raccordé côté cabinet (module M.02). ADMIN a une seconde interface vers Internet, réservée à l'outillage (lab).

### Schéma logique (couche 3)

```mermaid
graph TB
  NET(("Internet<br/>ISP1"))
  W1(["198.51.100.0/30"])
  W2(["198.51.100.4/30"])
  RS["RTR-SIEGE<br/>PAT vers 198.51.100.2<br/>routes statiques"]
  RA["RTR-ANNEXE<br/>PAT vers 198.51.100.6<br/>DHCP de l'annexe"]
  T(["Tunnel0 · GRE + IPsec<br/>10.10.254.0/30"])
  TR(["Transit<br/>10.10.255.0/30"])
  SC["SW-COEUR<br/>passerelles des VLAN<br/>DHCP du siège"]
  V10(["VLAN 10 BUREAUX<br/>10.10.10.0/24"])
  V20(["VLAN 20 TELEPHONIE<br/>10.10.20.0/24"])
  V30(["VLAN 30 IMPRIMANTES<br/>10.10.30.0/24"])
  V99(["VLAN 99 ADMINISTRATION<br/>10.10.99.0/24"])
  LA(["LAN ANNEXE<br/>10.20.10.0/24"])
  NET --- W1
  W1 ---|".2"| RS
  NET --- W2
  W2 ---|".6"| RA
  RS ---|".1"| T
  T ---|".2"| RA
  RS ---|".1"| TR
  TR ---|".2"| SC
  SC ---|".1"| V10
  SC ---|".1"| V20
  SC ---|".1"| V30
  SC ---|".1"| V99
  RA ---|".1"| LA
```

| Équipement | Routes statiques |
|---|---|
| RTR-SIEGE | `0.0.0.0/0` → `198.51.100.1` ; `10.10.0.0/16` → `10.10.255.2` ; `10.20.0.0/16` → `Tunnel0` |
| SW-COEUR | `0.0.0.0/0` → `10.10.255.1` |
| RTR-ANNEXE | `0.0.0.0/0` → `198.51.100.5` ; `10.10.0.0/16` → `Tunnel0` |

## 3. Inventaire

| Nom | Rôle | Site / emplacement | Modèle | Version logicielle | N° de série | Adresse d'administration | Fin de support |
|---|---|---|---|---|---|---|---|
| RTR-SIEGE | Routeur Internet, NAT, VPN | Siège, baie du rez-de-chaussée | IOL-XE (lab) | 17.15 | relevé par `show version` | `10.10.255.1` | à vérifier (module M.04) |
| SW-COEUR | Cœur, passerelles, DHCP | Siège, baie | IOL-L2-XE (lab) | 17.15 | idem | `10.10.99.1` | idem |
| SW-ETG1 | Accès, étage 1 | Siège, étage 1 | IOL-L2-XE (lab) | 17.15 | idem | `10.10.99.11` | idem |
| SW-ETG2 | Accès, étage 2 | Siège, étage 2 | IOL-L2-XE (lab) | 17.15 | idem | `10.10.99.12` | idem |
| SW-ACCUEIL | Accès, imprimante | Siège, **sous le bureau de l'accueil** | IOL-L2-XE (lab) | 17.15 | idem | `10.10.99.13` | idem |
| RTR-ANNEXE | Routeur Internet, NAT, VPN, DHCP | Annexe | IOL-XE (lab) | 17.15 | idem | `10.10.254.2` (par le VPN) | idem |

## 4. Plan d'adressage

### Blocs alloués

| Bloc | Usage |
|---|---|
| `10.10.0.0/16` | Siège (y compris le transit vers le routeur et le tunnel) |
| `10.20.0.0/16` | Annexe |
| `198.51.100.0/30`, `198.51.100.4/30` | Liens ISP1 (adresses publiques de l'opérateur) |

### Sous-réseaux

| VLAN | Nom | Sous-réseau | Passerelle | DHCP (plage, serveur) | Adresses fixes |
|---|---|---|---|---|---|
| 10 | BUREAUX | `10.10.10.0/24` | `.1` (SW-COEUR) | `.10` à `.254`, SW-COEUR | — |
| 20 | TELEPHONIE | `10.10.20.0/24` | `.1` (SW-COEUR) | `.10` à `.254`, SW-COEUR | — (aucun port dans ce VLAN) |
| 30 | IMPRIMANTES | `10.10.30.0/24` | `.1` (SW-COEUR) | aucun | `.50` imprimante de l'accueil |
| 99 | ADMINISTRATION | `10.10.99.0/24` | `.1` (SW-COEUR) | aucun | `.10` ADMIN, `.11` SW-ETG1, `.12` SW-ETG2, `.13` SW-ACCUEIL |
| — | LAN ANNEXE | `10.20.10.0/24` | `.1` (RTR-ANNEXE) | `.10` à `.254`, RTR-ANNEXE | — |

DNS distribué par DHCP : `8.8.8.8` (public, chez ISP1).

### Liaisons et adresses publiques

| Liaison / usage | Sous-réseau | Côté A | Côté B |
|---|---|---|---|
| ISP1 - RTR-SIEGE | `198.51.100.0/30` | ISP1 `.1` | RTR-SIEGE e0/0 `.2` (adresse de PAT du siège) |
| ISP1 - RTR-ANNEXE | `198.51.100.4/30` | ISP1 `.5` | RTR-ANNEXE e0/0 `.6` (adresse de PAT de l'annexe) |
| RTR-SIEGE - SW-COEUR | `10.10.255.0/30` | RTR-SIEGE e0/1 `.1` | SW-COEUR e0/0 `.2` |
| Tunnel siège - annexe | `10.10.254.0/30` | RTR-SIEGE Tunnel0 `.1` | RTR-ANNEXE Tunnel0 `.2` |

## 5. Conventions

- **Noms d'équipements** : `TYPE-EMPLACEMENT`, en majuscules, sans espace ni souligné. TYPE : `RTR` (routeur), `SW` (switch), `FW` (pare-feu), `AP` (borne). EMPLACEMENT : le site pour un équipement unique (`RTR-SIEGE`), sinon le rôle ou l'emplacement physique (`SW-COEUR`, `SW-ETG1`, `SW-ACCUEIL`). Un numéro final quand il y en a plusieurs du même rôle.
- **Descriptions d'interfaces** : `TYPE | VOISIN INTERFACE | précision`. TYPE : `INTERNET`, `VPN`, `LAN`, `UPLINK`, `TRUNK`, `ACCES`, `INUTILISE`. Les ports d'accès nomment le terminal et le VLAN ; les liens opérateur portent la référence du contrat.
- **VLAN** : 10 à 19 bureautique, 20 à 29 téléphonie, 30 à 39 périphériques, 99 administration, 999 parking (ports inutilisés, module M.04).
- **Adresses** : passerelle en `.1` ; équipements réseau et serveurs de `.2` à `.9` ; DHCP de `.10` à `.254`, sauf dans les VLAN sans DHCP (imprimantes, administration), où les adresses fixes sont notées ici et dans NetBox.

## 6. Routage, filtrage et services

| Sujet | Mise en œuvre |
|---|---|
| Routage interne | Statique (voir le tableau du schéma logique) |
| Sortie Internet | Siège : route par défaut vers ISP1, PAT sur l'adresse de RTR-SIEGE e0/0 (ACL `ACL-NAT`). Annexe : idem sur son propre lien (pas de passage par le siège) |
| VPN | GRE (`Tunnel0`) protégé par IPsec en mode transport, clé partagée, IKEv1, AES-256, SHA-256, groupe DH 14 |
| DHCP / DNS / NTP | DHCP : SW-COEUR (siège), RTR-ANNEXE (annexe). DNS : `8.8.8.8`. NTP : **aucun** |
| Journalisation / supervision | **Aucune** |
| Filtrage | Aucun filtrage interne ; pas d'ACL sur les accès d'administration |
| Accès d'administration | Telnet ou SSH, compte local `admin` partagé, mots de passe faibles et lisibles dans la configuration |

## 7. Points ouverts et risques connus

| Constat | Risque | Action proposée | Responsable | Échéance |
|---|---|---|---|---|
| Un seul accès Internet au siège | Coupure totale du siège (et du VPN) en cas de panne du lien ISP1 | Raccorder ISP2 avec bascule automatique | Ingénieur réseau | M.02 |
| Routage statique | Chaque nouveau réseau à déclarer à la main sur plusieurs équipements ; oubli = panne | Passer à OSPF | Ingénieur réseau | M.02 |
| Telnet, compte partagé, mots de passe faibles et en clair | Vol d'identifiants, accès non tracé | Socle de sécurité : SSH, secrets chiffrés, AAA, ACL d'administration | Ingénieur réseau | M.04 |
| Aucune sauvegarde de configuration | Reconstruction à la main en cas de panne matérielle | Sauvegarde quotidienne automatique et archive locale | Ingénieur réseau | M.04 |
| Ni NTP, ni Syslog | Journaux inexploitables (pas d'heure fiable), rien de conservé | NTP et Syslog vers ADMIN | Ingénieur réseau | M.04 |
| SW-ACCUEIL sous un bureau | Débranchement, boucle, accès physique libre, pas d'onduleur | Le déplacer dans la baie et tirer un câble jusqu'à l'imprimante | Gérant (travaux) | À planifier |
| VLAN 20 TELEPHONIE configuré mais vide | Configuration morte, pool DHCP inutile | Demander si un projet de téléphonie est prévu ; sinon supprimer | Gérant | À décider |
| `ACL-NAT` du siège autorise `10.20.0.0/16`, alors que l'annexe sort par son propre lien | Aucun aujourd'hui ; trace d'une ancienne architecture qui embrouille | Garder (secours possible de l'annexe par le siège) ou supprimer, et le noter | Ingénieur réseau | M.02 |
| Ports inutilisés actifs, dans le VLAN 1 | Branchement sauvage | Ports désactivés dans un VLAN parking | Ingénieur réseau | M.04 |
| DNS public distribué aux postes | Dépendance à Internet, pas de résolution interne | Acceptable pour la taille du cabinet ; à revoir si un serveur interne arrive | — | — |

## 8. Historique

| Version | Date | Auteur | Modification |
|---|---|---|---|
| 1.0 | Fin du module M.01 | Ingénieur réseau | Création après découverte complète du réseau |
