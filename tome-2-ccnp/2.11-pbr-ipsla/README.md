# Lab 2.11 · Deux opérateurs : IP SLA, routes suivies, NAT par route map et PBR

| | |
|---|---|
| **Niveau** | ★★★☆☆ |
| **Durée estimée** | 3 h |
| **Blueprint** | ENCOR v1.2 3.2.d (PBR), 4.4 (IP SLA), 3.3.b (NAT/PAT) ; ENARSI v1.2 1.6 (PBR), 4.5 (IP SLA) ; CCIE EI 1.2.c (PBR), 4.6 (IP SLA, suivi d'objets) |
| **Prérequis** | Lab 1.08 (NAT), lab 2.04 (IP SLA et suivi) |
| **Technologies** | IP SLA `icmp-echo`, objets de suivi avec délais, routes statiques suivies et flottantes, NAT par *route map* (`match interface`), PBR (`ip policy route-map`, `set ip next-hop verify-availability`), `debug ip policy` |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : IP SLA `icmp-echo` · objets de suivi avec délais · routes statiques suivies et flottantes · NAT par *route map* (`match interface`) · PBR (`ip policy route-map`, `set ip next-hop verify-availability`) · `debug ip policy`
> - **Points du blueprint** : ENCOR v1.2 3.2.d (PBR), 4.4 (IP SLA), 3.3.b (NAT/PAT) ; ENARSI v1.2 1.6 (PBR), 4.5 (IP SLA) ; CCIE EI 1.2.c (PBR), 4.6 (IP SLA, suivi d'objets)
> - **Avant de commencer** : Lab 1.08 (NAT), lab 2.04 (IP SLA et suivi)
> - **Au programme** : 10 tâches, 6 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 1 h 10 · P2 ≈ 20 min · P3 ≈ 1 h 10 · P4 ≈ 20 min (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [IP SLA, routes suivies et PBR](../../docs/fiches/ipsla-pbr.md) · [NAT / PAT](../../docs/fiches/nat.md) · [Adressage et routage statique](../../docs/fiches/routage-statique.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

L'agence de NetCorp vient de recevoir un second accès Internet : une ligne ADSL bon marché (opérateur B), en plus de la fibre (opérateur A). Le responsable réseau veut :

- que la fibre reste l'accès principal, et que l'ADSL prenne le relais **automatiquement** si la fibre tombe, y compris quand la panne est chez l'opérateur ;
- que le Wi-Fi des invités sorte toujours par l'ADSL, pour ne pas consommer la fibre ;
- que les sauvegardes vers le service en ligne (`9.9.9.9`) passent aussi par l'ADSL.

## Objectifs

- Détecter une panne en amont avec IP SLA, et choisir la bonne cible de supervision.
- Basculer une route par défaut avec une route suivie et une route flottante.
- Traduire les adresses selon l'opérateur de sortie.
- Router selon la source et la destination avec PBR, avec un repli si le prochain saut est mort.

## Topologie

![Topologie du lab 2.11](topology.svg)

<!-- labgen:resources:start -->
**6 nœuds** : 3 × Routeur opérateur (IOL-XE), 1 × Routeur IOL-XE 17.15, 2 × PC virtuel (VPCS)  
**RAM estimée** : ~2.4 Go · Fichier EVE : [`eve/Lab-2-11-PBR-IPSLA.zip`](eve/Lab-2-11-PBR-IPSLA.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **INET** | Ethernet0/1 | `100.64.1.2/30` | ISPA e0/1 |
| **INET** | Ethernet0/2 | `100.64.2.2/30` | ISPB e0/1 |
| **INET** | Loopback1 | `8.8.8.8/32` | DNS public |
| **INET** | Loopback2 | `9.9.9.9/32` | Service de sauvegarde en ligne |
| **INET** | Loopback4 | `192.0.2.1/32` | Cible de supervision n°1 |
| **INET** | Loopback5 | `192.0.2.2/32` | Cible de supervision n°2 |
| **ISPA** | Ethernet0/0 | `203.0.113.1/30` | R1 e0/1 |
| **ISPA** | Ethernet0/1 | `100.64.1.1/30` | INET e0/1 |
| **ISPB** | Ethernet0/0 | `198.51.100.1/30` | R1 e0/2 |
| **ISPB** | Ethernet0/1 | `100.64.2.1/30` | INET e0/2 |
| **R1** | Ethernet0/0 | `192.168.10.254/24` | PC1 eth0 |
| **R1** | Ethernet0/1 | `203.0.113.2/30` | ISPA e0/0 |
| **R1** | Ethernet0/2 | `198.51.100.2/30` | ISPB e0/0 |
| **R1** | Ethernet0/3 | `192.168.20.254/24` | PC2 eth0 |
| **PC1** | eth0 | `192.168.10.10/24` | R1 e0/0 |
| **PC2** | eth0 | `192.168.20.10/24` | R1 e0/3 |
<!-- labgen:addressing:end -->

## Mise en place

1. Importe `eve/Lab-2-11-PBR-IPSLA.zip` et démarre tous les nœuds.
2. R1 n'utilise que l'opérateur A : une route par défaut statique et un PAT sur e0/1. Le lien vers l'opérateur B est adressé mais inutilisé.
3. Les opérateurs et Internet sont prêts. INET héberge deux **cibles de supervision** (`192.0.2.1` et `192.0.2.2`) qui ne servent qu'aux sondes.

## Règles

- Ne modifie que R1.
- Pour simuler la panne d'un opérateur **en amont**, coupe le lien entre cet opérateur et INET (les deux côtés). Le lien entre R1 et l'opérateur reste *up*.
- Délais de suivi : 10 s avant de déclarer une panne, 30 s avant de déclarer un retour.

## Tâches

### Partie 1 : basculement de la route par défaut

**Tâche 1.** *(Papier)* Pourquoi une route statique vers `203.0.113.1` ne bascule-t-elle pas quand l'opérateur A tombe en amont ? Pourquoi ne faut-il pas surveiller `8.8.8.8` ?

**Tâche 2.** Crée une sonde IP SLA vers `192.0.2.1` toutes les 5 s (sans autre option) et l'objet de suivi 1 avec les délais demandés. Rends la route par défaut actuelle dépendante de cet objet, et ajoute une route flottante (distance 250) vers l'opérateur B.

**Tâche 3.** Que se passe-t-il pour la sonde elle-même quand la route par défaut bascule vers l'opérateur B ? Démontre le problème (coupe l'opérateur A en amont, observe `show track 1` et `show ip route static` pendant deux minutes), puis corrige-le de deux façons complémentaires.

**Tâche 4.** Crée la sonde 2 et l'objet de suivi 2 pour l'opérateur B, sur le même modèle.

### Partie 2 : NAT selon l'opérateur

**Tâche 5.** Opérateur A coupé, PC1 pingue `8.8.8.8` : ça ne passe pas. Pourquoi ? Remplace le PAT par deux règles de NAT par *route map*, une par interface de sortie. Vérifie avec `show ip nat translations`.

### Partie 3 : PBR

**Tâche 6.** Fais sortir tout le trafic du LAN des invités par l'opérateur B, avec un repli automatique sur le routage normal si l'opérateur B est en panne (objet 2). Vérifie avec `trace 8.8.8.8` sur PC2.

**Tâche 7.** Depuis PC2, pingue PC1. Si ça ne marche plus, explique pourquoi et corrige la politique.

**Tâche 8.** Fais passer le trafic des utilisateurs vers `9.9.9.9` par l'opérateur B, avec le même repli. Le reste du trafic des utilisateurs doit continuer par l'opérateur A.

**Tâche 9.** *(Papier)* Différence entre `set ip next-hop`, `set ip next-hop verify-availability` et `set ip default next-hop` ? Pourquoi le trafic généré par R1 lui-même n'est-il pas soumis à cette politique ?

### Partie 4 : recette des pannes

**Tâche 10.** Remplis ce tableau en simulant chaque situation (traces depuis PC1 et PC2) :

| Situation | PC1 → `8.8.8.8` | PC1 → `9.9.9.9` | PC2 → `8.8.8.8` |
|---|---|---|---|
| Nominal | | | |
| Opérateur A coupé en amont | | | |
| Opérateur B coupé en amont | | | |

Mesure aussi le temps de bascule et le temps de retour, et explique-les.

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **IP SLA, routes suivies et PBR** ([fiche](../../docs/fiches/ipsla-pbr.md))
>   - `ip sla schedule 1 life forever start-time now` : sans la planification, la sonde est définie mais ne s'exécute jamais (`show ip sla statistics` à `0`).
>   - La sonde doit **sortir par le lien surveillé** : précise `source-interface`/`source-ip` et, si besoin, une route statique /32 vers la cible via ce lien, sinon elle emprunte le meilleur chemin et ne détecte rien.
>   - `track 1 ip sla 1 reachability` (et non `state`) pour une sonde ICMP ; et ajoute `delay down 10 up 30` pour éviter le battement.
>   - Une route statique suivie (`ip route … track 1`) disparaît quand le track tombe : la route flottante doit exister avec une distance plus grande, sinon trou noir.
>   - PBR : `ip policy route-map` s'applique au trafic **entrant** sur l'interface des clients, pas au trafic émis par le routeur (`ip local policy` pour celui-ci) ; `set ip next-hop` sans `verify-availability` continue d'envoyer vers un prochain saut mort.
>   - Une route map PBR sans clause `match` applique le `set` à tout le trafic entrant ; et un `deny` dans la route map renvoie au routage normal, il ne jette pas le paquet.
> - **NAT / PAT** ([fiche](../../docs/fiches/nat.md))
>   - Sans `ip nat inside` **et** `ip nat outside` sur les bonnes interfaces, la règle existe mais rien n'est traduit : `show ip nat statistics` montre les interfaces.
>   - L'ACL du NAT décrit le trafic à traduire : avec `permit ip any any`, le trafic entre LAN internes passe aussi par le NAT ; exclure les réseaux internes (`deny`) avant le `permit`.
>   - `ip nat inside source list 1 interface e0/0 overload` : sans `overload`, un seul hôte à la fois sort (NAT dynamique un pour un sur une adresse).
>   - Une traduction en cours bloque la suppression de la règle (`%Dynamic mapping in use`) : `clear ip nat translation *` d'abord.
> - **Adressage et routage statique** ([fiche](../../docs/fiches/routage-statique.md))
>   - Une route statique vers une interface Ethernet sans prochain saut oblige le routeur à faire un ARP pour chaque destination : préfère `ip route … <next-hop>` ou `… <interface> <next-hop>`.
>   - Une route flottante (`ip route … 10`) ne bascule que si la route principale **disparaît** de la table : un lien qui reste up mais ne transmet plus ne déclenche rien (d'où IP SLA et `track`).
>   - Le routage est bidirectionnel : le ping échoue souvent parce que le **retour** n'a pas de route, pas l'aller. `traceroute` depuis les deux extrémités.
>   - `ip route 0.0.0.0 0.0.0.0` n'est pas annoncé par les IGP sans `default-information originate` (OSPF) ou `redistribute static` / route par défaut en EIGRP.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show ip sla statistics` | Deux sondes, code de retour `OK` |
| `show track brief` | Objets 1 et 2 `Up` |
| `show ip route static` | Défaut via `203.0.113.1` ; routes hôtes vers les cibles de supervision |
| `show route-map PBR-LAN` | Compteurs *Policy routing matches* qui augmentent |
| `trace 8.8.8.8` (PC1, PC2) | Deuxième saut `203.0.113.1` pour PC1, `198.51.100.1` pour PC2 |
| `show ip nat translations` | Adresses globales `203.0.113.2` et `198.51.100.2` selon le chemin |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show ip sla statistics` → Deux sondes, code de retour `OK`
> - [ ] `show track brief` → Objets 1 et 2 `Up`
> - [ ] `show ip route static` → Défaut via `203.0.113.1` ; routes hôtes vers les cibles de supervision
> - [ ] `show route-map PBR-LAN` → Compteurs *Policy routing matches* qui augmentent
> - [ ] `trace 8.8.8.8` (PC1, PC2) → Deuxième saut `203.0.113.1` pour PC1, `198.51.100.1` pour PC2
> - [ ] `show ip nat translations` → Adresses globales `203.0.113.2` et `198.51.100.2` selon le chemin
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : IP SLA `icmp-echo` · objets de suivi avec délais · routes statiques suivies et flottantes · NAT par *route map* (`match interface`) · PBR (`ip policy route-map`, `set ip next-hop verify-availability`) · `debug ip policy`.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 3 : la sonde suit la table de routage</summary>

La sonde suit la table de routage. Quand l'opérateur A tombe, elle part par la route par défaut… qui passe maintenant par l'opérateur B, avec l'adresse de e0/2, et réussit. Il faut épingler la cible sur l'opérateur A avec une route hôte, et fixer l'adresse source avec `source-interface`.
</details>

<details>
<summary>Tâche 5 : une règle de NAT par sortie</summary>

`route-map NAT-ISPA` avec `match ip address LAN` et `match interface Ethernet0/1`, puis `ip nat inside source route-map NAT-ISPA interface Ethernet0/1 overload`. Même chose pour l'opérateur B. N'oublie pas `ip nat outside` sur e0/2.
</details>

<details>
<summary>Tâche 7 : PBR s'applique à tout ce qui entre</summary>

Une ligne `deny` dans l'ACL d'une politique PBR ne bloque rien : elle signifie « routage normal pour ce trafic ».
</details>

## Pour aller plus loin

- Remplace la sonde ICMP par une sonde HTTP ou DNS, plus représentative d'un vrai service.
- Ajoute `ip local policy route-map` pour faire sortir le trafic Syslog de R1 par l'opérateur B.
- Avec un EEM (lab 2.40), envoie un message Syslog personnalisé à chaque bascule.

## Questions d'entretien

1. Comment détecter la panne d'un opérateur quand le lien local reste *up* ?
2. Qu'est-ce qu'une route statique flottante ?
3. Pourquoi faut-il un NAT par *route map* avec deux opérateurs ?
4. À quoi sert PBR ? Quelles sont ses limites ?
5. Que fait `verify-availability` ?
6. Pourquoi faut-il des délais sur un objet de suivi ?

## Solution

[SOLUTION.md](SOLUTION.md) et la configuration de [R1](configs/solution/R1.cfg).
