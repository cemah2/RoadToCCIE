# Solution · Lab 4.21 · Examen blanc complet

## Module 1 : Design (Helios rachète Nova)

| Q | Réponse | Justification |
|---|---|---|
| 1 | **b** | La traduction vers une plage unique (par exemple `10.50.x` ou une plage dédiée à la transition) tient le délai d'un mois et isole le chevauchement à la frontière. (a) est impossible en un mois ; (c) ne règle pas le chevauchement pour les flux entre sociétés ; (d) casse le siège d'Helios. |
| 2 | **a, b** | Le DMVPN réutilise l'Internet de Nova et la conception d'Helios (agences, IPsec) ; le MPLS se commande pour plus tard si les volumes le justifient. Étendre le VPLS (c) propage le niveau 2 de Nova ; (d) n'est pas chiffré. |
| 3 | **b** | eBGP entre deux AS est fait pour relier deux organisations : frontière claire, politiques explicites, filtres dans les deux sens. La redistribution mutuelle (a) et la fusion OSPF (d) mélangent les domaines de panne et les plans d'adressage chevauchants. |
| 4 | **Nova annonce seulement la plage de traduction (ses adresses vues par Helios) ; Helios annonce seulement les services nécessaires (`10.30.10.0/24` pour l'ERP et la messagerie, la voix si besoin)** | Le minimum nécessaire, filtré par des listes de préfixes ; jamais `10.10.0.0/16`, jamais la recherche. |
| 5 | **b** | L'isolement par VRF sans aucune fuite est la garantie structurelle ; le pare-feu est la défense en profondeur. Une ACL seule (a) est fragile ; un VLAN (d) n'isole pas le routage. |
| 6 | **2, 3, 1, 4** | DNS d'abord (pour que les changements se propagent vite), puis le routage et les filtres pour les nouveaux préfixes, puis la bascule des hôtes, enfin le nettoyage quand plus rien n'utilise l'ancien plan. |
| 7 | **b** | `local-as` présente l'ancien AS aux partenaires, `no-prepend` et `replace-as` le font disparaître des chemins, `dual-as` permet à chaque partenaire de passer à 65010 quand il le souhaite (lab 4.03). |
| 8 | **b** | Chaque site route ; Nova devient deux agences DMVPN comme les autres. Étendre le niveau 2 (a, c) propage les domaines de panne ; (d) aggrave le problème. |
| 9 | **a, b, c** | Inspection par zones, journalisation, moindre privilège. (d) va contre la décision de sécurité ; (e) n'a pas de sens pour Helios, dont les adresses sont uniques. |
| 10 | **Remarquer CS5 en EF à l'entrée du réseau d'Helios (ou à la frontière), pour que la voix de Nova entre dans la classe prioritaire d'Helios** | Les classes d'Helios reposent sur EF ; sans remarquage, la voix de Nova tomberait dans la classe par défaut. |
| 11 | **b** | Une seule source de vérité, avec l'état de transition explicite, et les mêmes contrôles automatiques : c'est ce qui permet à une petite équipe de suivre. |
| 12 | **b** | Un bloc résumable par société puis par site, cohérent avec le plan d'Helios (un `/64` par VLAN). |
| 13 | **a** | La traduction au plus près de la source rend le chevauchement invisible pour le reste du réseau : les hubs ne changent pas, le résumé `10.0.0.0/8` reste cohérent. |
| 14 | **a, b** | Le chevauchement et le contrôle des exportations sont les deux risques majeurs : l'un peut couper le siège d'Helios, l'autre est une faute réglementaire. |
| 15 | **b** | Les protections d'abord, la session ensuite ; puis vérifier ce qui est reçu et annoncé avant d'ouvrir les flux. |

Barème : Q1, Q3, Q6, Q9 et Q13 à 8 points, les autres à 6 (total 100).

## Module 2, partie Operate

| # | Cause | Correction |
|---|---|---|
| 1 | `switchport trunk native vlan 99` sur `Ethernet0/1` de SW3 (lien vers SW2), VLAN natif 1 en face. | `no switchport trunk native vlan 99` sur SW3. |
| 2 | SW2 a perdu `standby version 2` sur `Vlan99` : HSRPv1 et HSRPv2 ne se voient pas (adresses multicast différentes), chacun se croit seul et actif. | `standby version 2` sur `Vlan99` de SW2. |
| 3 | `spanning-tree mst 2 priority 16384` sur SW2 : SW1 (8192) devient racine de l'instance 2. | `spanning-tree mst 2 priority 4096` sur SW2. |
| 4 | `ip dhcp excluded-address 10.10.10.1 10.10.10.254` sur SW1 : plus aucune adresse à distribuer dans le pool `VLAN10`. | `no ip dhcp excluded-address 10.10.10.1 10.10.10.254`, puis `ip dhcp excluded-address 10.10.10.1 10.10.10.20`. |
| 5 | `passive-interface Ethernet0/1` dans `router ospf 1` de R1. | `no passive-interface Ethernet0/1`. |
| 6 | `tunnel key 101` sur BR1 : les hubs (clé 100) rejettent ses paquets GRE. | `tunnel key 100` sur `Tunnel100` de BR1. |
| 7 | `TS-DMVPN` de BR2 en AES-128 (`esp-aes`), les hubs proposent AES-256 : IKEv2 s'établit, la négociation de l'association IPsec échoue (*no proposal chosen*). | `crypto ipsec transform-set TS-DMVPN esp-aes 256 esp-sha256-hmac` (et `mode transport`) sur BR2. |
| 8 | La clé 1 de `HELIOS-OSPF` de R2 utilise HMAC-SHA-1 : les condensés ne correspondent plus à ceux de ses voisins. | `cryptographic-algorithm hmac-sha-256` dans la clé 1 de R2. |

Pièges : le ticket 2 ne touche que le VLAN 99 (les autres groupes de SW2 sont en version 2) ; le ticket 7 se lit avec `show crypto ikev2 sa` (établie) puis `show crypto ipsec sa` (vide) ; le ticket 8 ne se voit pas dans la configuration de l'interface, mais dans la chaîne de clés.

## Module 2, partie Deploy

La solution est la référence Helios ([`configs/solution/`](configs/solution/)) ; les explications détaillées sont dans les corrigés de [4.19](../4.19-examen-blanc-deploy-1/SOLUTION.md) (sections 5 et 6) et de [4.20](../4.20-examen-blanc-deploy-2/SOLUTION.md).

### Le test de résilience

`Ethernet0/0` de R1 coupé :

1. R1 perd sa session avec ISP1. R2, qui préférait ISP1 par R1 (préférence 200), choisit désormais ISP2 et l'annonce à R1 en iBGP.
2. La route par défaut de R2 vient maintenant de BGP : R2 l'annonce dans OSPF (métrique 20). R1, dont la route par défaut est maintenant celle d'OSPF (distance 110 contre 200 pour l'iBGP), cesse de l'annoncer. Le siège sort par R2, traduit en `203.0.113.129`, et le retour revient par ISP2 grâce au `/25` de R2.
3. Le tunnel de R1 perd sa source : les agences et DC1 n'ont plus que R2 comme NHS et comme voisin EIGRP ; R2 leur annonce `10.0.0.0/8` et la route par défaut (redistribuée de BGP, puisqu'elle est désormais eBGP sur R2).
4. Le siège joint toujours les agences par R2 (externes OSPF de métrique 200, seules restantes) et le datacenter par le MPLS.
5. Les passerelles HSRP ne bougent pas : SW1 et SW2 ont toujours une route par défaut (objet de suivi 1).

L'IPv6 vers Internet est perdu (seul R1 a un accès IPv6) : c'est une limite connue de la conception, à signaler dans le dossier.
