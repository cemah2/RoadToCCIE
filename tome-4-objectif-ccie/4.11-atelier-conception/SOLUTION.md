# Solution · Lab 4.11 · Atelier de conception (Helios)

> Un corrigé possible parmi d'autres : d'autres choix sont recevables s'ils satisfont les exigences et sont justifiés. C'est l'architecture retenue pour les labs 4.15 à 4.21.

## Livrable 1 : analyse du besoin

| Type | Exigence | Source |
|---|---|---|
| Fonctionnelle | Agences raccordées au siège et au datacenter, nouvelles agences sans refonte | Docs 1, 2 |
| Fonctionnelle | Diffusion vidéo vers toutes les agences | Doc 6 |
| Fonctionnelle | Site web et messagerie en IPv6 | Doc 5 |
| Disponibilité | Aucun point unique de panne au siège (opérateur, routeur, commutateur) | Doc 1, incidents 2 et 3 |
| Performance | Téléphonie protégée de bout en bout | Doc 1, incident 4 |
| Sécurité | Segmentation, chiffrement sur Internet, administration SSH dédiée, journaux horodatés, protection de l'accès | Doc 4, incident 5 |
| Exploitabilité | Protocoles standards, configurations homogènes, équipe réduite | Doc 6 |
| Contrainte | Pas de nouvelle licence pendant deux ans (exclut le SD-WAN), MPLS conservé trois ans, accès grand public en agence | Docs 1, 5 |
| Hypothèse | Les nouveaux équipements supportent IKEv2, NHRP, EIGRP nommé et OSPFv3 | — |

| Incident | Cause technique | Exigence |
|---|---|---|
| 1. Boucle | Arbre couvrant absent ou par défaut, VLAN 1 partout, pas de protection | Arbre couvrant maîtrisé, BPDU Guard, conception sans boucle active |
| 2. Panne Internet | Opérateur unique, VPN dépendants de cet accès | Deux opérateurs, deux hubs |
| 3. Panne du routeur | Routeur unique, routage statique | Redondance des routeurs et des passerelles, routage dynamique |
| 4. Voix hachée | Pas de QoS, la sauvegarde sature le lien | Classification et file prioritaire, lissage au débit réel |
| 5. DHCP pirate | Accès non protégé | DHCP snooping |

## Livrable 2 : campus du siège

- **Distribution en niveau 3, accès en niveau 2 doublement raccordé** (SW1, SW2 en distribution ; SW3, SW4 en accès). *Écarté* : l'accès routé, plus robuste mais qui impose des commutateurs d'accès de niveau 3 et casse les VLAN étendus encore nécessaires à l'IPBX.
- **VLAN** : 10 utilisateurs, 20 voix, 99 administration ; plus aucun hôte dans le VLAN 1.
- **MST** (une région, instance 1 pour les VLAN 10 et 99 avec la racine sur SW1, instance 2 pour le VLAN 20 avec la racine sur SW2) : répartition des liens montants, convergence rapide, standard. *Écarté* : Rapid PVST+ (une instance par VLAN, moins évolutif), et le « sans arbre couvrant » (risque de l'incident 1).
- **HSRPv2** aligné sur les racines MST (SW1 actif pour 10 et 99, SW2 pour 20), avec suivi de la route par défaut. *Écarté* : GLBP (partage par hôte, mais comportement moins prévisible avec MST) ; VRRP aurait convenu aussi (standard).
- **EtherChannel LACP** entre SW1 et SW2.
- **DHCP** sur SW1 (pools par VLAN), DHCP snooping sur l'accès, BPDU Guard sur les ports d'accès.

## Livrable 3 : routage et WAN

- **Siège** : OSPF aire 0 (standard, rapide, compétences existantes), liens point à point authentifiés.
- **Agences** : **DMVPN phase 3** à deux hubs (R1 sur ISP1, R2 sur ISP2), IKEv2 et IPsec, *front-door VRF* dans les agences. Une nouvelle agence n'ajoute aucune ligne sur les hubs ; le trafic entre agences passe en direct. *Écartés* : IPsec statique (une configuration par paire), SD-WAN (licences), GRE sans chiffrement (exigence de sécurité).
- **Routage dans le tunnel** : **EIGRP nommé**, agences en *stub*, hubs qui résument `10.0.0.0/8` et annoncent une route par défaut. Convergence rapide, configuration identique dans chaque agence. *Écarté* : OSPF sur DMVPN (une aire pour toutes les agences, inondations, DR à gérer) ; iBGP (très bon aussi, mais plus d'objets à maîtriser pour l'équipe).
- **Datacenter** : MPLS conservé comme chemin principal siège–datacenter (contrat, débit garanti, priorité transportée), DMVPN en secours par l'accès Internet du datacenter.
- **Redistribution** : OSPF ⇄ EIGRP sur R1 et R2 (deux points) avec étiquettes (110 pour ce qui vient d'OSPF, 100 pour ce qui vient d'EIGRP) et refus croisés ; BGP vers OSPF sur R3 avec l'étiquette 65010, que les hubs ne réinjectent pas dans EIGRP.
- **Préférences** : siège vers datacenter par R3 (métrique externe 10 contre 100 et 200) ; datacenter vers siège par MPLS (eBGP, distance 20, plus précis que le résumé EIGRP) ; agences vers le siège par R1 (métrique d'amorçage plus faible), R2 en secours.

## Livrable 4 : Internet

- eBGP avec ISP1 (R1) et ISP2 (R2), iBGP entre R1 et R2 avec `next-hop-self`.
- **Sortant** : ISP1 préféré (préférence locale 200 à l'entrée de R1), ISP2 en secours ; route par défaut OSPF annoncée par les deux, R1 avec la meilleure métrique.
- **Entrant et NAT** : chaque routeur traduit vers une adresse de « sa » moitié du préfixe (R1 : `203.0.113.1` dans `203.0.113.0/25`, R2 : `203.0.113.129` dans `203.0.113.128/25`) et annonce sa moitié en plus du `/24` : le retour du trafic traduit arrive toujours sur le routeur qui l'a traduit.

## Livrable 5 : services

- **QoS** : marquage EF de la voix à l'entrée des routeurs du siège (frontière de confiance sur les équipements administrés), LLQ dans un lisseur au débit réel vers le MPLS et vers chaque agence (QoS par tunnel avec `ip nhrp group`).
- **Multicast** : PIM-SM, RP sur SW1, découvert par BSR (standard, pas de RP statique à maintenir dans chaque agence) ; traversée du DMVPN avec `ip pim nbma-mode` sur les hubs.
- **IPv6** : la première année, le siège (VLAN utilisateurs et voix) et Internet : OSPFv3 au siège, BGP IPv6 avec ISP1, préfixe `2001:db8:10::/48`. Les agences suivront.
- **Supervision** : NTP (opérateur, puis R1 et R2 pour le reste), Syslog et SNMPv3 vers un serveur du VLAN 99, NetFlow sur la bordure Internet, IP SLA et EEM pour surveiller ISP1.
- **Automatisation** : un serveur Linux dans le VLAN 99 (sauvegardes, contrôles de conformité par Python ou Ansible).

## Livrable 6 : sécurité

| Exigence | Réponse |
|---|---|
| Séparer les trafics | VLAN distincts, VLAN d'administration non annoncé hors du siège |
| Chiffrer sur Internet | IPsec IKEv2 sur le DMVPN |
| Administration | SSH v2, comptes locaux nominatifs (`scrypt`), ACL de VTY limitée au VLAN 99 et aux loopbacks, AAA |
| Journaux et horloge | Syslog, SNMPv3, NTP partout |
| Protéger l'accès | DHCP snooping, BPDU Guard, (802.1X à terme) |

## Livrable 7 : adressage et schéma

| Bloc | Usage |
|---|---|
| `10.10.0.0/16` | Siège : VLAN `10.10.10.0/24`, `10.10.20.0/24`, `10.10.99.0/24`, liens `10.10.254.0/24`, loopbacks `10.10.255.0/24` |
| `10.30.0.0/16` | Datacenter |
| `10.41.0.0/16`, `10.42.0.0/16`… | Une agence par `/16` (résumable, extensible) |
| `10.200.0.0/24` | Tunnel DMVPN |
| `203.0.113.0/24` | Préfixe public (NAT) |
| `2001:db8:10::/48` | IPv6 du siège (un `/64` par VLAN : `:10::`, `:20::`) |
| AS | 65010 (Helios), 65101 et 65102 (opérateurs Internet), 65000 (MPLS) |

Le schéma cible est celui des labs 4.15 à 4.21 : deux routeurs de bordure qui sont aussi les hubs DMVPN, un CE MPLS, deux commutateurs de distribution, deux d'accès, le datacenter en double raccordement (MPLS et DMVPN), les agences en DMVPN.

## Livrable 8 : phasage et risques

1. **Campus** (MST, VLAN, HSRP) un week-end, l'ancien commutateur de cœur en place jusqu'à validation ; retour arrière : rebrancher les étages sur l'ancien cœur.
2. **OSPF et bordures** : R1 remplace l'ancien routeur, R2 et ISP2 ajoutés ; retour arrière : routes statiques de l'ancien routeur conservées dans un fichier.
3. **DMVPN** agence par agence, l'ancien VPN en parallèle avec une distance administrative plus haute ; retour arrière : supprimer le tunnel DMVPN de l'agence.
4. **MPLS sur R3**, puis secours DMVPN du datacenter.
5. **Services** (QoS, multicast, IPv6, supervision).

Risques : la redistribution en deux points (boucles si les étiquettes sont oubliées) ; la dépendance à l'Internet grand public des agences (prévoir une 4G de secours) ; la charge de l'équipe pendant la migration (formation, procédures écrites).

## Grille de notation

| Livrable | Points | Ce qui compte |
|---|---|---|
| 1 | 15 | Chaque incident relié à une cause et à une exigence |
| 2 | 15 | Cohérence MST / HSRP, protections de l'accès |
| 3 | 20 | Choix du WAN justifié par les contraintes, redistribution sans boucle, préférences explicites |
| 4 | 10 | Symétrie NAT et annonces |
| 5 | 15 | QoS au bon endroit, multicast à travers le WAN |
| 6 | 10 | Réponse à chaque point |
| 7 | 10 | Adressage résumable par site |
| 8 | 5 | Phasage réaliste et retour arrière |
