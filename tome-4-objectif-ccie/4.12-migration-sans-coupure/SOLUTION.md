# Solution · Lab 4.12 · Migration sans coupure

> Sorties abrégées, données à titre indicatif. Configurations finales : [`configs/solution/`](configs/solution/) ; les étapes intermédiaires sont décrites ici.

## Phase 0 : préparer

### Tâche 1

```
H1# show ip sla statistics 1
        Number of successes: 812
        Number of failures: 3
H1# traceroute 10.10.4.10
  1 10.10.1.1   2 10.1.19.2   3 10.1.49.2   4 10.10.4.10
R1# copy running-config flash:avant-migration.cfg
R1# show ip route | redirect flash:routes-avant.txt
```

Les quelques échecs initiaux datent du démarrage : c'est le chiffre de référence. EIGRP passe par OLD : bande passante minimale 10 Mb/s contre 4 Mb/s par l'anneau.

Squelette de procédure :

| Étape | Action | Vérification | Retour arrière |
|---|---|---|---|
| 1 | OSPF partout, distance 200 | Voisins, base, chemins identiques, sonde | `no router ospf 1` |
| 2 | Bascule par routeur (distances) | Table de routage, sonde | Remettre les distances |
| 3 | Redistribution sur R2 | `O E2` partout, sonde | Retirer la redistribution OSPF |
| 4 | Retrait d'EIGRP | Plus aucune route EIGRP, sonde | Recoller la configuration sauvegardée |
| 5 | Drainage puis arrêt d'OLD | Nouveau chemin, sonde | `no max-metric`, `no shutdown` |

## Phase 1 : OSPF en parallèle

### Tâche 2

```
router ospf 1                     ! sur R1, R2, R3, R4 et OLD
 router-id 10.0.0.x
 auto-cost reference-bandwidth 100000
 passive-interface default
 no passive-interface Ethernet0/0
 no passive-interface Ethernet0/1
 no passive-interface Ethernet0/2      ! R1, R4 (vers OLD)
 network 10.0.0.0 0.255.255.255 area 0
 distance 200
interface range Ethernet0/0 - 2
 ip ospf network point-to-point
```

`distance 200` place toutes les routes OSPF au-dessus d'EIGRP interne (90) **et** externe (170) : OSPF calcule tout, n'installe rien.

```
R1# show ip route ospf
R1# show ip ospf rib 10.10.4.0
*>  10.10.4.0/24, Intra, cost 30000, area 0
      via 10.1.19.2, Ethernet0/2
```

Les coûts OSPF (référence 100 Gb/s) donnent 10 000 pour un lien à 10 Mb/s et 25 000 pour un lien à 4 Mb/s : vers le LAN de H2, 30 000 par OLD contre 60 000 par l'anneau. OSPF passe aussi par OLD. C'est essentiel : pendant la phase 2, certains routeurs suivront OSPF et d'autres EIGRP. Si les deux protocoles choisissaient des chemins différents, un routeur basculé pourrait envoyer vers un voisin non basculé qui renvoie vers lui : une **boucle** le temps de la bascule.

## Phase 2 : basculer

### Tâche 3

Sur chaque routeur :

```
router ospf 1
 no distance 200
router eigrp 100
 distance eigrp 120 180
```

OSPF interne (110) passe devant EIGRP interne (120) ; EIGRP externe passe à 180. Ordre conseillé : d'abord les routeurs périphériques (R3), puis ceux du chemin mesuré en commençant par l'aval (R4), enfin R1 et OLD ; avec des chemins identiques, l'ordre n'a pas d'effet sur le trafic, mais il limite l'exposition si une erreur se glisse. Les routes du partenaire n'existent encore que dans EIGRP : elles restent `D EX` (distance 180), seul chemin disponible. La sonde ne doit pas bouger.

## Phase 3 : déplacer la redistribution

### Tâche 4

D'abord **ajouter** la redistribution dans OSPF, puis **retirer** celle d'EIGRP :

```
router ospf 1                      ! R2
 redistribute static subnets tag 3030
router eigrp 100
 no redistribute static metric 10000 100 255 1 1500
```

Dans cet ordre, il existe à tout instant au moins une route vers le partenaire ; `O E2` (110) remplace `D EX` (180) sans interruption. Dans l'ordre inverse, la route disparaît le temps que l'autre soit annoncée.

## Phase 4 : retirer EIGRP

### Tâche 5

Contrôles du « Go » : `show ip route eigrp` vide sur tous les routeurs ; `show ip eigrp topology` ne contient que des chemins aussi connus d'OSPF ; la sonde est stable. Ensuite, `no router eigrp 100` routeur par routeur, en surveillant la sonde. Le critère d'arrêt (« No-Go ») : une seule route encore installée par EIGRP.

## Phase 5 : retirer OLD

### Tâche 6

```
router ospf 1                      ! OLD
 max-metric router-lsa
```

OLD annonce tous ses liens avec la métrique maximale (65 535) : il reste dans la topologie mais n'est plus un transit. R1 et R4 choisissent l'anneau (60 000 contre 85 535 vers le LAN de H2), en douceur : les nouveaux chemins sont calculés avant que l'ancien ne disparaisse.

```
H1# traceroute 10.10.4.10
  1 10.10.1.1   2 10.1.12.2   3 10.1.24.2   4 10.10.4.10
```

Ensuite : `shutdown` sur les interfaces d'OLD, et sur `Ethernet0/2` de R1 et de R4. Avant tout cela, il faut vérifier que l'anneau (4 Mb/s) absorbe le trafic qu'OLD portait (10 Mb/s) : NetFlow ou compteurs d'interfaces sur les heures chargées.

## Phase 6 : la procédure

### Tâche 7 (papier)

Une procédure complète comprend :

1. **Prérequis** : sauvegardes, accès console à chaque routeur, état de référence relevé, sonde en place, validation par le responsable du changement.
2. **Fenêtre et communication** : date, durée, interlocuteurs, message aux utilisateurs.
3. **Étapes numérotées**, chacune avec la commande exacte, le résultat attendu et le délai d'observation.
4. **Points de contrôle** : après chaque étape, comparaison avec l'état de référence ; seuil d'arrêt (par exemple, plus de deux échecs de la sonde).
5. **Retour arrière** de chaque étape, testé à l'avance, avec son temps d'exécution.
6. **Clôture** : configurations sauvegardées, documentation (schémas, plan d'adressage) mise à jour, compte rendu.

## Réponses aux questions d'entretien

1. Faire tourner le nouveau protocole en parallèle sans effet (distance plus haute), vérifier qu'il calcule les mêmes chemins, basculer par la distance, déplacer les redistributions, retirer l'ancien protocole une fois inutile.
2. Pendant la bascule, deux routeurs voisins peuvent suivre deux protocoles différents : si leurs chemins diffèrent, des boucles transitoires apparaissent.
3. Leur distance (170 en EIGRP, 110 en OSPF) n'est pas dans le même ordre que celle des routes internes : une redistribution ajoutée trop tôt fait basculer les externes avant tout le reste.
4. Le drainer : `max-metric router-lsa` en OSPF, `set-overload-bit` en IS-IS, `graceful-shutdown` en BGP, ou une métrique dégradée en EIGRP ; puis l'arrêter quand plus rien ne passe par lui.
5. Prérequis, étapes précises, vérifications, critères d'arrêt, retours arrière, communication et clôture documentaire.
