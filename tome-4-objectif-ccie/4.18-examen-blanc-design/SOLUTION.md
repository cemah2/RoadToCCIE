# Solution · Lab 4.18 · Examen blanc : module Design

| Q | Réponse | Justification |
|---|---|---|
| 1 | **b** | VXLAN EVPN étend le niveau 2 sans étendre l'arbre couvrant ni l'inondation inconnue (apprentissage par le plan de contrôle), avec une passerelle locale sur chaque site. (a) étend les boucles et l'arbre couvrant entre sites ; (c) est une technologie propriétaire en fin de vie ; (d) ne permet pas la migration à chaud sans changer d'adresse. |
| 2 | **a, b, c** | Toute extension de niveau 2 partage un domaine de diffusion (boucles, tempêtes) et un domaine de panne, et crée des allers-retours (« trombone ») entre sites. MACsec est un choix de sécurité, pas une conséquence ; l'underlay peut être n'importe quel protocole. |
| 3 | **2, 3, 4, 1** | L'ARP gratuit déclenche l'apprentissage local à Marseille ; le leaf annonce la route de type 2 avec un numéro de séquence (*MAC mobility*) supérieur ; Lyon voit une annonce plus récente et retire la sienne ; les autres VTEP basculent. |
| 4 | **1550 au minimum, 9216 en pratique** | VXLAN ajoute 50 octets (Ethernet interne, VXLAN, UDP, IP externe). On configure des trames *jumbo* (9216) sur tout l'underlay pour garder de la marge. |
| 5 | **b** | Deux fibres dans le même fourreau ne sont qu'un seul chemin face à un coup de pelleteuse. Un second chemin, même modeste, et une stratégie contre la scission (site témoin, priorité de site) évitent que chaque datacenter continue seul avec des données divergentes. |
| 6 | **b** | eBGP entre sites borne les domaines de panne et les recalculs, et permet des politiques par site. Une aire OSPF unique (a) propage chaque événement aux deux sites. |
| 7 | **c** | Le fournisseur décide d'abord sur la longueur du préfixe : des préfixes plus précis par l'interconnexion l'emportent sur tout le reste, quelle que soit sa préférence pour le VPN ou l'AS-path. (a) et (b) n'agissent qu'après la longueur du préfixe ou ne sont pas pris en compte ; (d) n'agit que sur notre trafic sortant. |
| 8 | **a, c** | Agréger et filtrer explicitement en sortie (et se protéger en entrée). Les routes d'hôtes (b) épuiseraient la limite et couperaient la session. |
| 9 | **b** | BFD détecte la panne en moins d'une seconde, des deux côtés, et le fournisseur l'accepte. Pour (d), le temps de maintien négocié est le plus petit des deux, donc 3 s s'appliquerait, mais une session BGP à 3 s de maintien est fragile (un pic de charge suffit à la couper) ; c'est exactement le rôle de BFD. |
| 10 | **Préférence locale** (par exemple 200) **sur les routes reçues par l'interconnexion privée** | Elle est transmise à tous les routeurs iBGP d'Altis, contrairement au *weight* qui est local à un routeur. |
| 11 | **b** | Le trafic SaaS sort au plus près, sur un accès Internet local, avec une sécurité équivalente à celle du siège ; le MPLS reste pour le trafic interne. (c) ajoute de la latence et ne soulage pas le MPLS des entrepôts. |
| 12 | **b** | Avec un contrôleur derrière un WAN limité, la commutation locale évite de remonter tout le trafic ; le groupe FlexConnect partage les clés pour l'itinérance rapide entre bornes. |
| 13 | **a, b, c** | Isolement par VRF, absence de sortie, filtrage au plus près. Mélanger avec les caméras (d) élargit la surface d'attaque. |
| 14 | **b** | Le flux reste local : un VLAN, la surveillance IGMP pour ne pas inonder tous les ports, et un *querier* (aucun routeur multicast dans ce VLAN). Rien ne doit traverser le WAN. |
| 15 | **b** | Un tunnel chiffré sur Internet ouvre le site à temps, avec une préférence qui fera du MPLS le chemin principal à sa livraison ; le tunnel deviendra le secours. |
| 16 | **DSCP EF (46), catégorie AC_VO (voix), UP 6** | Correspondance usuelle entre DSCP et WMM ; la signalisation (CS3) va en AC_VI ou AC_BE selon la politique, mais la voix va en AC_VO. |
| 17 | **a, b, c** | 802.1X là où c'est possible, MAB et profilage ailleurs, autorisation dynamique, déploiement progressif pour ne pas bloquer l'exploitation. |
| 18 | **2, 3, 4, 1** | D'abord l'inventaire (la vérité), puis la mesure des écarts sans risque, puis la chaîne de validation, enfin le déploiement progressif. |
| 19 | **b** | La télémétrie par abonnement donne des mesures fines et régulières sans surcharger les équipements ; SNMP à 30 s reste grossier et coûteux. |
| 20 | **b** | Migrer, vérifier, isoler (dégrader les annonces : *max-metric*, AS-path allongé ou communautés), puis intervenir : la maintenance ne coupe rien. |

## Erreurs fréquentes

- Q2 : cocher « MACsec obligatoire » parce que la fibre traverse un domaine public : utile, mais pas une conséquence du niveau 2.
- Q7 : choisir l'AS-path par réflexe ; le document B1 donne l'ordre de décision du fournisseur, et le préfixe le plus long vient en premier.
- Q9 : réduire les minuteurs BGP au lieu d'utiliser BFD.
- Q14 : faire traverser le WAN par un flux qui n'a rien à y faire.
- Q18 : déployer avant d'avoir mesuré les écarts.

## Barème

Chaque question vaut 5 points (total 100). Une question à choix multiple ou à classement n'est comptée que si elle est entièrement juste. Seuil indicatif : 70.
