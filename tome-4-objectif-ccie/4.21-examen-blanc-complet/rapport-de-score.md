# Rapport de score · examen blanc 4.21

> À remplir **après** la correction, comme le rapport que Cisco envoie après l'épreuve : un résultat par domaine du blueprint, pas une note globale. C'est ce document, et pas le total, qui dit quoi refaire. Copie-le dans ton journal à chaque passage pour comparer d'un essai à l'autre.

| | |
|---|---|
| **Date du passage** | |
| **Essai n°** | |
| **Durée réelle** | module 1 : ___ (3 h) · module 2 : ___ (5 h) |
| **Conditions** | seul, sans notes, documentation Cisco seule autorisée : ☐ oui ☐ non (si non, le score ne compte pas) |

## 1. Résultat par module

Les deux modules se réussissent **séparément** : un excellent module 2 ne compense pas un module 1 raté. Seuil retenu pour ce blanc : 70 % dans chaque module, et 75 % au total.

| Module | Points obtenus | Sur | % | Seuil | Résultat |
|---|---|---|---|---|---|
| Module 1 · Design | | 100 | | 70 | ☐ acquis ☐ à refaire |
| Module 2 · Operate (tickets) | | 40 | | | |
| Module 2 · Deploy | | 60 | | | |
| **Module 2 · total** | | **100** | | **70** | ☐ acquis ☐ à refaire |
| **Total** | | **200** | | **75** | |

## 2. Module 1 : par question et par domaine

Une question à choix multiple ou à classement ne rapporte des points que si elle est **entièrement** juste.

| Question | Points | Domaine du blueprint | Obtenu | Si raté : pourquoi ? (lecture, connaissance, piège) |
|---|---|---|---|---|
| Q1 | 8 | 1.2 routage (VRF, chevauchement) | | |
| Q2 | 6 | 3.1 et 3.3 transport (GRE, DMVPN) | | |
| Q3 | 8 | 1.5 BGP | | |
| Q4 | 6 | 1.5 BGP, 1.2 résumés | | |
| Q5 | 6 | 4.2 sécurité du réseau | | |
| Q6 | 8 | 1.2 routage, méthode de migration | | |
| Q7 | 6 | 1.5.d manipulation d'AS_PATH | | |
| Q8 | 6 | 3.2 MPLS, 2.2 SD-WAN | | |
| Q9 | 8 | 4.2 sécurité | | |
| Q10 | 6 | 4.4 QoS | | |
| Q11 | 6 | 5.x automatisation, source de vérité | | |
| Q12 | 6 | 1.2 adressage IPv6 | | |
| Q13 | 8 | 3.3 DMVPN | | |
| Q14 | 6 | conception, risques | | |
| Q15 | 6 | exploitation, ordre des opérations | | |

| Domaine (module 1) | Points possibles | Obtenus | % |
|---|---|---|---|
| 1.x Routage (1.2, 1.5) | 42 | | |
| 2.x et 3.x Transport, SD-WAN (2.2, 3.1, 3.2, 3.3) | 28 | | |
| 4.x Sécurité et services (4.2, 4.4) | 20 | | |
| 5.x Automatisation | 6 | | |
| Méthode et conception | 4 | | |

Les points possibles par domaine sont indicatifs : plusieurs questions touchent deux domaines, compte-les dans celui qui a fait la différence.

## 3. Module 2 : par domaine

| Domaine | Points | Obtenus | Vérification qui a échoué (recopie la commande) | Cause |
|---|---|---|---|---|
| 1.1 Commutation (tickets 1 à 4) | 20 | | | |
| 1.4 OSPF (tickets 5, 8) | 10 | | | |
| 3.3 DMVPN, IPsec (tickets 6, 7) | 10 | | | |
| 1.3 EIGRP dans le tunnel | 6 | | | |
| 1.2 Redistribution | 6 | | | |
| 1.5 BGP et 4.5.d NAT | 12 | | | |
| 3.2 MPLS L3VPN | 10 | | | |
| 1.6 Multicast | 5 | | | |
| 4.5 IPv6 | 6 | | | |
| 4.4 QoS | 5 | | | |
| 4.3 et 4.6 Services, supervision | 5 | | | |
| 4.1 Sécurité des équipements | 5 | | | |
| Test de résilience (coupure `Ethernet0/0` de R1) | éliminatoire | ☐ passé ☐ échoué | | |

## 4. Analyse

**Les trois causes d'erreur les plus fréquentes dans un module 2** (coche celles qui t'ont coûté des points) :

- ☐ **Lecture** : une contrainte de l'énoncé non respectée (« sans route statique », « sans toucher R3 »), une exigence oubliée dans une liste longue. Remède : surligner chaque contrainte, et relire l'énoncé **avant** de déclarer une section finie.
- ☐ **Vérification** : une tâche « sûrement bonne » qui ne l'était pas (adjacence montée mais route absente, NAT configuré mais pas de traduction). Remède : la commande `show` de preuve pour chaque exigence, et le ping de bout en bout, pas seulement le voisin.
- ☐ **Temps** : plus de vingt minutes sur un ticket, et des sections entières non commencées. Remède : l'ordre des points par heure (tickets courts d'abord, puis les sections Deploy les mieux dotées), et une limite par ticket au-delà de laquelle on passe.
- ☐ **Persistance** : une configuration perdue à un rechargement (`write memory` oublié, interface `shutdown` dans la startup). Remède : `write memory` à chaque section, `show startup-config | section …` en fin d'épreuve.
- ☐ **Connaissance** : une technologie que tu ne sais pas configurer sans la solution. Remède : l'[index par blueprint](../../docs/index-blueprint.md) pour retrouver le lab, et le refaire à l'aveugle.

**Ce que je refais avant le prochain essai** (trois labs au maximum, sinon ce n'est pas un plan) :

| Lab à refaire | Pourquoi (quel point de ce rapport) | Date prévue |
|---|---|---|
| | | |
| | | |
| | | |

**Date du prochain essai complet** (au moins deux semaines plus tard, le temps de refaire les labs ci-dessus) : ________

## 5. Comparaison entre essais

| Essai | Date | Module 1 | Module 2 | Total | Domaine le plus faible |
|---|---|---|---|---|---|
| 1 | | | | | |
| 2 | | | | | |
| 3 | | | | | |

Deux essais consécutifs au-dessus des seuils, avec des domaines faibles différents à chaque fois (donc sans trou systématique), c'est le signal que tu peux réserver l'épreuve.
