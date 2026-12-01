# Lab 1.22 · Dépannage des interfaces et de la couche 2

| | |
|---|---|
| **Niveau** | ★★☆☆☆ |
| **Durée estimée** | 2 h |
| **Blueprint** | CCNA v2.0 : 1.1 (interfaces et câbles), 1.6 (connectivité des postes Windows, macOS, Linux), 2.4 (dépannage), 2.1 (VLAN et trunks), 4.7 (port-security) |
| **Prérequis** | Labs 1.01, 1.02 et 1.11 |
| **Technologies** | Méthode de dépannage par couches, états des interfaces, err-disabled, base VLAN, trunks (VLAN autorisés, VLAN natif), encapsulation 802.1Q, compteurs d'erreurs, câblage cuivre et fibre |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : Méthode de dépannage par couches · états des interfaces · err-disabled · base VLAN · trunks (VLAN autorisés, VLAN natif) · encapsulation 802.1Q · compteurs d'erreurs · câblage cuivre et fibre
> - **Points du blueprint** : CCNA v2.0 : 1.1 (interfaces et câbles), 1.6 (connectivité des postes Windows, macOS, Linux), 2.4 (dépannage), 2.1 (VLAN et trunks), 4.7 (port-security)
> - **Avant de commencer** : Labs 1.01, 1.02 et 1.11
> - **Au programme** : 5 tâches, 7 tests de validation, 6 questions d'entretien
> - **Fiches de révision** : [VLAN et trunks](../../docs/fiches/vlan-trunks.md) · [Méthode de dépannage](../../docs/fiches/depannage.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Lundi matin, cinq tickets attendent l'équipe réseau, tous sur le même site de deux étages. Ce lab ne demande **aucune configuration nouvelle** : le réseau a été construit, puis abîmé. Tu vas appliquer une **méthode** de dépannage, ticket par ticket, et rédiger une fiche de résolution pour chacun. La seconde partie te fait lire des compteurs d'interface et raisonner sur le câblage, ce qu'EVE-NG ne peut pas simuler.

## Objectifs

- Dépanner du bas vers le haut : physique, liaison, réseau.
- Choisir la bonne commande `show` pour chaque hypothèse.
- Reconnaître les pannes classiques de couche 2 : err-disabled, VLAN absent, trunk incomplet, VLAN natif, encapsulation.
- Interpréter les compteurs d'erreurs d'une interface.
- Choisir le bon câble ou le bon module optique.
- Rédiger une fiche de résolution claire.

## Topologie

![Topologie du lab 1.22](topology.svg)

<!-- labgen:resources:start -->
**7 nœuds** : 1 × Routeur IOL-XE 17.15, 2 × Switch IOL-L2-XE 17.15, 4 × PC virtuel (VPCS)  
**RAM estimée** : ~1.8 Go · Fichier EVE : [`eve/Lab-1-22-Depannage-L2.zip`](eve/Lab-1-22-Depannage-L2.zip)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **R1** | Ethernet0/0 | - | SW1 e0/0 |
| **R1** | Ethernet0/0.10 | `192.168.10.254/24` | VLAN 10 COMPTA |
| **R1** | Ethernet0/0.20 | `192.168.20.254/24` | VLAN 20 RH |
| **SW1** | Ethernet0/0 | - | R1 e0/0 |
| **SW1** | Ethernet0/1 | - | SW2 e0/1 |
| **SW1** | Ethernet1/0 | - | PC1 eth0 |
| **SW1** | Ethernet1/1 | - | PC2 eth0 |
| **SW2** | Ethernet0/1 | - | SW1 e0/1 |
| **SW2** | Ethernet1/0 | - | PC3 eth0 |
| **SW2** | Ethernet1/1 | - | PC4 eth0 |
| **PC1** | eth0 | `192.168.10.1/24` | SW1 e1/0 |
| **PC2** | eth0 | `192.168.20.2/24` | SW1 e1/1 |
| **PC3** | eth0 | `192.168.10.3/24` | SW2 e1/0 |
| **PC4** | eth0 | `192.168.20.4/24` | SW2 e1/1 |
<!-- labgen:addressing:end -->

**Ce qui devrait fonctionner** : VLAN 10 COMPTA et 20 RH présents sur les deux switchs, transportés par les trunks (VLAN natif 999 partout), routés par R1. Chaque PC joint sa passerelle `.254` et tous les autres PC.

## Mise en place

1. Importe `eve/Lab-1-22-Depannage-L2.zip` et démarre tous les nœuds.
2. Les pannes sont **dans les configurations de démarrage**. Ne les cherche pas en lisant les configurations complètes : pars des symptômes, comme en production.
3. Pour chaque ticket, remplis une fiche :

| Rubrique | Contenu |
|---|---|
| Symptôme | Ce que constate l'utilisateur, reproduit par toi |
| Hypothèses | Les causes possibles, de la couche la plus basse à la plus haute |
| Diagnostic | Les commandes passées et ce qu'elles montrent |
| Cause | La cause réelle |
| Correction | Les commandes appliquées |
| Vérification | La preuve que le problème est résolu, sans effet de bord |

## Règles

- Une correction ne doit pas casser autre chose : vérifie aussi ce qui fonctionnait.
- Ne réécris pas les configurations : corrige seulement ce qui est en cause.

## Partie 1 : les tickets

**Ticket 1.** « PC1, à la comptabilité au 1ᵉʳ étage, n'a plus de réseau depuis ce matin. Il a pourtant redémarré son poste. »

**Ticket 2.** « Tout le service RH est coupé : aucun poste RH ne joint la passerelle, aux deux étages. »

**Ticket 3.** « PC3, le nouveau poste de la comptabilité au 2ᵉ étage, ne joint même pas PC1, qui est dans le même service. »

**Ticket 4.** « Le ticket 2 est résolu pour PC2, mais PC4, aux RH du 2ᵉ étage, ne marche toujours pas. »

**Ticket 5.** « La supervision reçoit des messages d'erreur réguliers de SW1 et SW2. Les utilisateurs ne se plaignent de rien. »

## Partie 2 : compteurs et câblage (papier)

**Tâche 6.** Pour chacun de ces extraits de `show interfaces`, donne la cause la plus probable et la première action à mener.

```
(A) GigabitEthernet1/0/5 is up, line protocol is up
      Full-duplex, 1000Mb/s
      5 minute input rate 18000000 bits/sec
      124557 input errors, 124310 CRC, 0 frame, 0 overrun, 0 ignored
      0 runts, 0 giants
```

```
(B) FastEthernet0/12 is up, line protocol is up
      Half-duplex, 100Mb/s
      0 input errors, 0 CRC
      18234 collisions, 2210 late collision, 0 deferred
```

```
(C) GigabitEthernet1/0/48 is up, line protocol is up
      Full-duplex, 1000Mb/s
      reliability 255/255, txload 251/255, rxload 12/255
      Input queue: 0/375/0/0 (size/max/drops/flushes); Total output drops: 4486211
```

```
(D) TenGigabitEthernet1/1/1 is up, line protocol is up
      Full-duplex, 10Gb/s
      0 input errors, 0 CRC
      0 runts, 25890 giants
```

**Tâche 7.** Choisis le support pour chaque liaison et justifie :
1. un poste à 80 m du local technique, en 1 Gbit/s ;
2. une borne Wi-Fi 6 à 70 m, en 2,5 Gbit/s et alimentée en PoE+ ;
3. deux switchs dans deux bâtiments distants de 3 km, en 10 Gbit/s ;
4. deux switchs dans la même baie, en 10 Gbit/s ;
5. un serveur à 40 m, en 10 Gbit/s, avec le câblage cuivre existant de catégorie 6.

**Tâche 8.** Un collègue branche deux switchs anciens avec un câble droit, et le lien ne monte pas. Il le remplace par un câble croisé, et le lien monte. Explique. Pourquoi ce problème n'existe-t-il presque plus aujourd'hui ?

## Partie 3 : côté poste de travail (papier et poste Linux)

**Tâche 9.** Un utilisateur appelle : « je n'ai pas de réseau ». Avant de toucher au switch, tu dois savoir ce que voit **son** poste. Complète le tableau des commandes équivalentes sur les trois systèmes que tu rencontreras en entreprise, puis exécute la colonne Linux sur un poste Linux d'un autre lab (le poste LNX1 du lab 0.04 ou 1.07, par exemple), ou sur ta propre machine :

| Besoin | Windows | macOS | Linux |
|---|---|---|---|
| Adresse, masque, passerelle, serveurs DNS, MAC | | | |
| Renouveler le bail DHCP | | | |
| Vider le cache DNS | | | |
| Table ARP / voisins | | | |
| Joindre la passerelle, puis une adresse publique, puis un nom | | | |
| Chemin vers la destination | | | |
| Ports en écoute et connexions | | | |
| Réseau Wi-Fi associé, signal, canal, sécurité | | | |

**Tâche 10.** Pour chacune de ces situations observées **sur le poste**, dis où se situe très probablement le problème (poste, switch, DHCP, routage, DNS, Wi-Fi) et quelle est la commande suivante, côté réseau :

1. Adresse `169.254.23.7`, masque `255.255.0.0`, pas de passerelle.
2. Adresse `192.168.10.57/24`, passerelle `192.168.10.254` qui ne répond pas au `ping`, mais le poste voisin, lui, la joint.
3. Passerelle joignable, `ping 8.8.8.8` fonctionne, `ping www.exemple.fr` répond « hôte inconnu ».
4. Tout fonctionne en filaire ; en Wi-Fi, le poste est associé, a une adresse, mais perd 30 % des paquets vers la passerelle.
5. Le poste a une adresse correcte mais sa table ARP montre deux MAC différentes pour la passerelle selon les minutes.

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **VLAN et trunks** ([fiche](../../docs/fiches/vlan-trunks.md))
>   - Un port en `switchport mode dynamic auto` des deux côtés ne formera **jamais** de trunk : au moins un côté doit être `desirable` ou `trunk`. Vérifie avec `show interfaces trunk`, pas seulement `show vlan`.
>   - Le VLAN natif doit être identique aux deux extrémités d'un trunk (`%CDP-4-NATIVE_VLAN_MISMATCH`) ; sinon le trafic non étiqueté change de VLAN en silence.
>   - Un VLAN qui n'existe pas dans la base du switch n'est pas transporté même s'il est autorisé sur le trunk : `show vlan brief` avant `show interfaces trunk`.
>   - `switchport trunk allowed vlan 10` **remplace** la liste ; pour ajouter, c'est `allowed vlan add 10`. Erreur classique qui coupe tous les autres VLAN.
>   - En VTP serveur/client, un switch avec un numéro de révision supérieur écrase la base de VLAN de tout le domaine : passe les nouveaux switches en `transparent` ou remets la révision à zéro (changer le nom de domaine) avant de les raccorder.
> - **Méthode de dépannage** ([fiche](../../docs/fiches/depannage.md))
>   - Changer deux choses à la fois : si ça remarche, tu ne sais pas pourquoi ; si ça casse davantage, tu ne sais pas quoi défaire. Une action, une vérification, une note.
>   - Partir de l'hypothèse avant des faits : le ticket dit « le VPN est tombé », la panne est un câble ; commence par `show ip interface brief`, `show cdp neighbors`, `show logging` **avant** toute commande spécifique.
>   - Oublier le chemin de retour : un ping qui échoue se dépanne depuis les **deux** bouts (`traceroute` dans chaque sens) ; la moitié des « routes manquantes » manquent côté destination.
>   - Un `debug` sans `debug condition` ni ACL sur un routeur chargé peut le faire tomber : `terminal monitor`, `logging buffered debugging`, et `undebug all` prêt dans le presse-papiers.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Vérification | Résultat attendu |
|---|---|
| `show interfaces status` sur SW1 et SW2 | Tous les ports utilisés `connected`, aucun `err-disabled` |
| `show vlan brief` sur SW2 | VLAN 10 et 20 actifs, avec leurs ports |
| `show interfaces trunk` sur SW1 et SW2 | Natif 999 ; VLAN 10, 20 et 999 autorisés et actifs des deux côtés |
| `show vlans` sur R1 | Sous-interfaces en VLAN 10 et 20 |
| Depuis chaque PC : ping des trois autres PC | Succès |
| Journaux de SW1 et SW2 | Plus de message `NATIVE_VLAN_MISMATCH` ni `PVID` |
| Tâche 9, colonne Linux | Les huit commandes exécutées sur un poste Linux et comprises |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show interfaces status` sur SW1 et SW2 → Tous les ports utilisés `connected`, aucun `err-disabled`
> - [ ] `show vlan brief` sur SW2 → VLAN 10 et 20 actifs, avec leurs ports
> - [ ] `show interfaces trunk` sur SW1 et SW2 → Natif 999 ; VLAN 10, 20 et 999 autorisés et actifs des deux côtés
> - [ ] `show vlans` sur R1 → Sous-interfaces en VLAN 10 et 20
> - [ ] Depuis chaque PC : ping des trois autres PC → Succès
> - [ ] Journaux de SW1 et SW2 → Plus de message `NATIVE_VLAN_MISMATCH` ni `PVID`
> - [ ] Tâche 9, colonne Linux → Les huit commandes exécutées sur un poste Linux et comprises
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : Méthode de dépannage par couches · états des interfaces · err-disabled · base VLAN · trunks (VLAN autorisés, VLAN natif) · encapsulation 802.1Q · compteurs d'erreurs · câblage cuivre et fibre.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>La méthode</summary>

1. **Reproduis** le symptôme toi-même.
2. **Physique et liaison** : `show interfaces status`, `show interfaces <if>` (état, compteurs), `show cdp neighbors`.
3. **VLAN et trunks** : `show vlan brief`, `show interfaces <if> switchport`, `show interfaces trunk`, `show mac address-table`.
4. **Réseau** : adresse et passerelle du PC, `show ip interface brief` et `show vlans` sur le routeur, ping de proche en proche.
5. Change **une seule chose** à la fois, et vérifie.
</details>

<details>
<summary>Ticket 1 : un port qui ne s'allume plus</summary>

`show interfaces status err-disabled`, puis `show port-security interface …`. Quelle adresse MAC le port attend-il, et laquelle a-t-il vue ?
</details>

<details>
<summary>Tickets 3 et 4 : regarder les deux côtés</summary>

Un trunk a deux extrémités, et un VLAN doit exister **sur chaque switch** qu'il traverse. Compare `show interfaces trunk` sur SW1 et SW2, colonne par colonne.
</details>

<details>
<summary>Tâche 6 : les compteurs</summary>

**CRC** : trames abîmées (câble, connecteur, interférences, duplex). **Late collisions** : presque toujours un **désaccord de duplex**. **Output drops** : l'interface ne peut pas envoyer tout ce qu'on lui confie (congestion). **Giants** : trames plus grandes que la MTU (*jumbo frames* d'un côté seulement).
</details>

## Pour aller plus loin

- Recrée ces pannes dans un autre lab pour un collègue, et chronomètre sa résolution.
- Sur un switch physique, `test cable-diagnostics tdr interface …` mesure la longueur d'un câble et localise une coupure.
- Une fibre se dépanne avec la puissance optique : `show interfaces transceiver detail` donne les puissances émise et reçue (en dBm), à comparer aux seuils du module.

## Questions d'entretien

1. Décrivez votre méthode de dépannage quand un utilisateur n'a « plus de réseau ».
2. Qu'est-ce qu'un port err-disabled ? Citez trois causes.
3. Que se passe-t-il quand le VLAN natif diffère aux deux extrémités d'un trunk ?
4. Un lien montre des collisions tardives : quelle est la cause probable ?
5. Quelle distance maximale pour du cuivre en Ethernet ? Et pour de la fibre multimode et monomode ?
6. Qu'est-ce que l'auto-MDIX ?

## Solution

[SOLUTION.md](SOLUTION.md) et les configurations corrigées de [R1](configs/solution/R1.cfg), [SW1](configs/solution/SW1.cfg) et [SW2](configs/solution/SW2.cfg).
