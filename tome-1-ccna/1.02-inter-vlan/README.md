# Lab 1.02 · Routage inter-VLAN : router-on-a-stick puis switch L3

| | |
|---|---|
| **Niveau** | ★☆☆☆☆ |
| **Durée estimée** | 1 h 30 |
| **Blueprint** | CCNA v2.0 : 2.1.a (interfaces L2/L3), 2.1.d (SVI), 3.1 (lecture de la table de routage) |
| **Prérequis** | Lab 1.01 |
| **Technologies** | Sous-interfaces 802.1Q (router-on-a-stick), SVI, `ip routing`, port routé, route statique de résumé, autostate des SVI |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : Sous-interfaces 802.1Q (router-on-a-stick) · SVI · `ip routing` · port routé · route statique de résumé · autostate des SVI
> - **Points du blueprint** : CCNA v2.0 : 2.1.a (interfaces L2/L3), 2.1.d (SVI), 3.1 (lecture de la table de routage)
> - **Avant de commencer** : Lab 1.01
> - **Au programme** : 11 tâches, 8 tests de validation, 5 questions d'entretien
> - **Fiches de révision** : [Routage inter-VLAN](../../docs/fiches/vlan-trunks.md) · [Adressage et routage statique](../../docs/fiches/routage-statique.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Le site a trois VLAN : utilisateurs, téléphonie et serveurs. Pour démarrer vite, l'intégrateur précédent a prévu de faire le routage entre VLAN sur le routeur R1, par un seul lien trunk (*router-on-a-stick*). Tu commences par cette solution (partie A). Le trafic augmente et le lien R1–SW1 devient un goulot d'étranglement. Tu migres alors le routage inter-VLAN sur le switch de distribution SW1 (partie B), **sans changer l'adressage des postes**.

## Objectifs

- Configurer des sous-interfaces 802.1Q sur un routeur.
- Comprendre le chemin du trafic inter-VLAN et ses limites en router-on-a-stick.
- Activer le routage sur un switch, créer des SVI et un port routé.
- Planifier une migration pour limiter la coupure et éviter les conflits d'adresses.
- Écrire une route statique de résumé.
- Comprendre quand une SVI est *up/up* (mécanisme d'autostate).

## Topologie

![Topologie du lab 1.02](topology.svg)

<!-- labgen:resources:start -->
**6 nœuds** : 1 × Routeur IOL-XE 17.15, 1 × Switch L3 IOL-L2-XE 17.15, 1 × Switch IOL-L2-XE 17.15, 3 × PC virtuel (VPCS)  
**RAM estimée** : ~1.8 Go · Fichier EVE : [`eve/Lab-1-02-Inter-VLAN.zip`](eve/Lab-1-02-Inter-VLAN.zip)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **R1** | Ethernet0/0 | `10.0.1.1/30` | SW1 e0/0 |
| **R1** | Ethernet0/0.10 | `192.168.10.254/24` | Partie A : passerelle VLAN 10 |
| **R1** | Ethernet0/0.20 | `192.168.20.254/24` | Partie A : passerelle VLAN 20 |
| **R1** | Ethernet0/0.30 | `192.168.30.254/24` | Partie A : passerelle VLAN 30 |
| **R1** | Loopback0 | `10.255.0.1/32` | Simule un serveur distant |
| **SW1** | Ethernet0/0 | `10.0.1.2/30` | R1 e0/0 |
| **SW1** | Ethernet0/1 | - | SW2 e0/1 |
| **SW1** | Ethernet1/0 | - | PC3 eth0 |
| **SW1** | Vlan10 | `192.168.10.254/24` | Partie B : passerelle VLAN 10 |
| **SW1** | Vlan20 | `192.168.20.254/24` | Partie B : passerelle VLAN 20 |
| **SW1** | Vlan30 | `192.168.30.254/24` | Partie B : passerelle VLAN 30 |
| **SW2** | Ethernet0/1 | - | SW1 e0/1 |
| **SW2** | Ethernet1/0 | - | PC1 eth0 |
| **SW2** | Ethernet1/1 | - | PC2 eth0 |
| **PC1** | eth0 | `192.168.10.1/24` | SW2 e1/0 |
| **PC2** | eth0 | `192.168.20.2/24` | SW2 e1/1 |
| **PC3** | eth0 | `192.168.30.3/24` | SW1 e1/0 |
<!-- labgen:addressing:end -->

**VLAN** (déjà créés dans la configuration initiale des switchs) : 10 UTILISATEURS, 20 TELEPHONIE, 30 SERVEURS, 999 NATIF.

## Mise en place

1. Importe `eve/Lab-1-02-Inter-VLAN.zip` dans EVE-NG et démarre tous les nœuds.
2. Configuration initiale : les VLAN, les ports d'accès et les trunks sont prêts sur SW1 et SW2. Sur R1, seule la Loopback0 est configurée et e0/0 est désactivée. Les PC ont leur adresse et leur passerelle `.254`.

## Règles

- L'adressage et la passerelle des PC ne doivent **jamais** changer.
- Partie B : pas de protocole de routage dynamique, uniquement des routes statiques.

## Tâches

### Partie A : router-on-a-stick

**Tâche 1.** Sur R1, active e0/0 et crée une sous-interface par VLAN (`e0/0.10`, `e0/0.20`, `e0/0.30`) avec l'encapsulation 802.1Q et l'adresse de passerelle du plan.

**Tâche 2.** Depuis chaque PC, pingue sa passerelle, puis les deux autres PC. Depuis PC1, lance `trace 192.168.30.3` : combien de sauts, et par quelle adresse ?

**Tâche 3.** Sur R1, observe `show ip route connected` et `show vlans`. Explique pourquoi un échange entre PC1 et PC2, pourtant branchés sur le même switch SW2, traverse **deux fois** le lien SW1–R1.

### Partie B : migration vers le switch L3

**Tâche 4.** Avant de toucher à quoi que ce soit, écris l'ordre des opérations de la migration. Réfléchis à deux contraintes :
- la même adresse `.254` ne doit jamais être active à deux endroits en même temps ;
- la coupure pour les utilisateurs doit être la plus courte possible.

**Tâche 5.** Sur SW1, active le routage IP et crée les SVI des VLAN 10, 20 et 30 avec l'adresse `.254`, **en les laissant désactivées** pour l'instant.

**Tâche 6.** Bascule : supprime les sous-interfaces de R1, puis active les SVI de SW1. Vérifie que les PC pinguent à nouveau leur passerelle et se joignent entre eux.

**Tâche 7.** Transforme le lien R1–SW1 en lien routé `10.0.1.0/30` : R1 e0/0 en `.1`, SW1 e0/0 en **port routé** `.2`.

**Tâche 8.** Configure le routage statique :
- SW1 : une route par défaut vers R1 ;
- R1 : **une seule** route statique qui couvre exactement les trois réseaux 192.168.10.0/24, 192.168.20.0/24 et 192.168.30.0/24, et le moins d'adresses en trop possible.

**Tâche 9.** Depuis PC1, vérifie avec `trace` le chemin vers PC2 puis vers `10.255.0.1` (la Loopback0 de R1). Compare avec la tâche 2.

**Tâche 10.** Autostate des SVI :
1. Désactive SW1 e1/0, le port de PC3. L'interface Vlan30 reste-t-elle *up* ? Pourquoi ?
2. Aucun poste du VLAN 30 n'est branché sur SW2 : retire le VLAN 30 de la liste autorisée sur le trunk SW1 e0/1 ↔ SW2 e0/1 (des deux côtés). Refais le test.
3. Réactive SW1 e1/0.

**Tâche 11.** Sauvegarde les configurations.

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **Routage inter-VLAN** ([fiche](../../docs/fiches/vlan-trunks.md))
>   - Une SVI reste `down/down` tant qu'aucun port actif n'appartient au VLAN (ou qu'un trunk ne l'autorise) : ce n'est pas un problème de configuration de la SVI.
>   - Sur un switch L3, `ip routing` n'est pas activé par défaut sur toutes les plateformes : sans lui, les SVI répondent au ping mais le routage entre VLAN ne se fait pas.
>   - En router-on-a-stick, `encapsulation dot1Q 10` se tape **avant** l'adresse IP sur la sous-interface, et le port physique doit être `no shutdown` sans adresse.
>   - Le VLAN natif en router-on-a-stick se déclare avec `encapsulation dot1Q 1 native` ; sinon le trafic non étiqueté est ignoré.
> - **VLAN et trunks** ([fiche](../../docs/fiches/vlan-trunks.md))
>   - Un port en `switchport mode dynamic auto` des deux côtés ne formera **jamais** de trunk : au moins un côté doit être `desirable` ou `trunk`. Vérifie avec `show interfaces trunk`, pas seulement `show vlan`.
>   - Le VLAN natif doit être identique aux deux extrémités d'un trunk (`%CDP-4-NATIVE_VLAN_MISMATCH`) ; sinon le trafic non étiqueté change de VLAN en silence.
>   - Un VLAN qui n'existe pas dans la base du switch n'est pas transporté même s'il est autorisé sur le trunk : `show vlan brief` avant `show interfaces trunk`.
>   - `switchport trunk allowed vlan 10` **remplace** la liste ; pour ajouter, c'est `allowed vlan add 10`. Erreur classique qui coupe tous les autres VLAN.
> - **Adressage et routage statique** ([fiche](../../docs/fiches/routage-statique.md))
>   - Une route statique vers une interface Ethernet sans prochain saut oblige le routeur à faire un ARP pour chaque destination : préfère `ip route … <next-hop>` ou `… <interface> <next-hop>`.
>   - Une route flottante (`ip route … 10`) ne bascule que si la route principale **disparaît** de la table : un lien qui reste up mais ne transmet plus ne déclenche rien (d'où IP SLA et `track`).
>   - Le routage est bidirectionnel : le ping échoue souvent parce que le **retour** n'a pas de route, pas l'aller. `traceroute` depuis les deux extrémités.
>   - `ip route 0.0.0.0 0.0.0.0` n'est pas annoncé par les IGP sans `default-information originate` (OSPF) ou `redistribute static` / route par défaut en EIGRP.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Moment | Commande | Résultat attendu |
|---|---|---|
| Partie A | `show ip interface brief` (R1) | `Ethernet0/0.10`, `.20`, `.30` en up/up avec leurs `.254` |
| Partie A | `trace 192.168.30.3` (PC1) | 2 lignes : `192.168.10.254` puis `192.168.30.3` |
| Partie B | `show ip route` (SW1) | `C` pour 192.168.10/20/30.0/24 et 10.0.1.0/30, `S*` 0.0.0.0/0 via 10.0.1.1 |
| Partie B | `show ip route static` (R1) | Une seule route `S` qui pointe vers 10.0.1.2 |
| Partie B | `show interfaces e0/0 switchport` (SW1) | `Switchport: Disabled` (port routé) |
| Partie B | `trace 192.168.20.2` (PC1) | 2 lignes : `192.168.10.254` (désormais SW1) puis `192.168.20.2` |
| Partie B | `trace 10.255.0.1` (PC1) | 2 lignes : `192.168.10.254` puis `10.0.1.1` |
| Tâche 10.2 | `show ip interface brief \| include Vlan30` (SW1) | Avec e1/0 coupée, Vlan30 passe `down/down` |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show ip interface brief` (R1) → `Ethernet0/0.10`, `.20`, `.30` en up/up avec leurs `.254`
> - [ ] `trace 192.168.30.3` (PC1) → 2 lignes : `192.168.10.254` puis `192.168.30.3`
> - [ ] `show ip route` (SW1) → `C` pour 192.168.10/20/30.0/24 et 10.0.1.0/30, `S*` 0.0.0.0/0 via 10.0.1.1
> - [ ] `show ip route static` (R1) → Une seule route `S` qui pointe vers 10.0.1.2
> - [ ] `show interfaces e0/0 switchport` (SW1) → `Switchport: Disabled` (port routé)
> - [ ] `trace 192.168.20.2` (PC1) → 2 lignes : `192.168.10.254` (désormais SW1) puis `192.168.20.2`
> - [ ] `trace 10.255.0.1` (PC1) → 2 lignes : `192.168.10.254` puis `10.0.1.1`
> - [ ] include Vlan30` (SW1) → Avec e1/0 coupée, Vlan30 passe `down/down`
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 5 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : Sous-interfaces 802.1Q (router-on-a-stick) · SVI · `ip routing` · port routé · route statique de résumé · autostate des SVI.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 1 : syntaxe d'une sous-interface</summary>

```
interface Ethernet0/0.10
 encapsulation dot1Q 10
 ip address ...
```
L'interface physique e0/0 n'a pas d'adresse IP, mais elle doit être `no shutdown`.
</details>

<details>
<summary>Tâche 4 : un ordre possible</summary>

Préparer (SVI créées mais `shutdown`) → retirer l'ancienne passerelle → activer la nouvelle → vérifier → nettoyer. Côté PC, le cache ARP contient encore l'adresse MAC de l'ancienne passerelle. Le switch envoie un ARP gratuit à l'activation de la SVI, et un `clear arp` sur le PC règle les cas récalcitrants.
</details>

<details>
<summary>Tâche 8 : calcul du résumé</summary>

Écris le troisième octet de 10, 20 et 30 en binaire. Combien de bits de poids fort sont communs ? Le préfixe obtenu doit contenir les trois réseaux. Il y a forcément quelques réseaux en trop.
</details>

<details>
<summary>Tâche 10 : quand une SVI est-elle up ?</summary>

Une SVI est *up/up* si le VLAN existe et qu'au moins un port du VLAN est en état *forwarding* : un port d'accès actif, ou un trunk qui transporte ce VLAN.
</details>

## Pour aller plus loin

- Ajoute un VLAN natif sur une sous-interface de R1 (`encapsulation dot1Q 999 native`) : à quoi cela sert-il ?
- Mesure le débit traversant e0/0 de R1 en partie A (`show interfaces e0/0 | include rate`) pendant un `ping -t` entre PC1 et PC2, puis refais la mesure en partie B.
- Sur SW1, compare `show ip cef` et `show ip route` : que représente la table CEF ?

## Questions d'entretien

1. Quels sont les avantages et les inconvénients du router-on-a-stick ?
2. Qu'est-ce qu'une SVI, et quand passe-t-elle *up/up* ?
3. Quelle est la différence entre une SVI et un port routé (`no switchport`) ?
4. Pourquoi faut-il `ip routing` sur un switch, alors qu'un routeur route par défaut ?
5. Quel est le risque d'une route de résumé trop large ?

## Solution

La solution détaillée est dans [SOLUTION.md](SOLUTION.md), les configurations finales (fin de partie B) dans [`configs/solution/`](configs/solution/).
