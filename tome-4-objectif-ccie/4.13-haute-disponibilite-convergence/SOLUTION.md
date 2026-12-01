# Solution · Lab 4.13 · Haute disponibilité et convergence

> Sorties abrégées et durées données à titre indicatif : les mesures dépendent de la charge du serveur EVE. Configurations complètes : [`configs/solution/`](configs/solution/).

## Partie 1 : mesurer l'existant

### Tâche 1

| Panne | Détection | Interruption mesurée |
|---|---|---|
| (a) arrêt de G1 | HSRP : G2 attend 10 s (maintien) sans *hello* | ≈ 10 s |
| (b) lien G1–C1 coupé côté C1 | G1 ne voit rien (son interface reste `up`) ; OSPF attend 40 s (intervalle de mort) | ≈ 40 s pour le trafic de G1 vers C1 |
| (c) lien ISP–C1 coupé côté ISP | C1 garde sa session BGP jusqu'à 180 s (maintien) ; ISP a BFD, il bascule son retour en moins d'une seconde, mais l'aller reste sur le lien mort | ≈ 180 s |

## Partie 2 : la passerelle

### Tâche 2

```
track 1 interface Ethernet0/0 line-protocol         ! G1
track 2 interface Ethernet0/1 line-protocol
track 3 list boolean or
 object 1
 object 2
interface Ethernet0/2
 standby 1 timers msec 250 msec 750
 standby 1 preempt delay minimum 30
 standby 1 track 3 decrement 20
```

Avec 250/750 ms, G2 prend la main en moins d'une seconde (G2 a les mêmes minuteurs). Le délai de préemption de 30 s laisse à G1, au redémarrage, le temps d'établir OSPF avant de reprendre le trafic : sinon il deviendrait actif sans route, et l'on perdrait plus qu'à la panne. La liste booléenne `or` reste `up` tant qu'un des deux liens l'est : G1 ne cède que s'il perd **les deux** (110 − 20 = 90 < 100).

Remarque : `line-protocol` ne voit pas la panne (b), l'interface restant `up`. Un suivi plus fin passerait par BFD (`track … bfd` ou `standby bfd` selon les versions) ou par la présence d'une route.

## Partie 3 : le cœur

### Tâche 3

```
interface Ethernet0/0                ! et chaque lien du cœur
 bfd interval 100 min_rx 100 multiplier 3
router ospf 1
 bfd all-interfaces
 timers throttle spf 10 100 5000
 timers throttle lsa 10 100 5000
 timers lsa arrival 10
```

BFD détecte la panne en 300 ms et prévient OSPF, qui supprime l'adjacence sans attendre 40 s. Les temporisations exponentielles lancent le premier SPF après 10 ms, le suivant après 100 ms, puis doublent jusqu'à 5 s si les événements s'enchaînent : rapide pour une panne isolée, prudent pendant une rafale. Panne (b) : ≈ 300 à 400 ms.

### Tâche 4

```
router ospf 1                        ! G1 et G2
 fast-reroute per-prefix enable prefix-priority low
G1# show ip route repair-paths 0.0.0.0
O*E2  0.0.0.0/0 [110/10] via 10.1.0.2, Ethernet0/0
                [RPR][110/20] via 10.1.0.6, Ethernet0/1
```

G1 précalcule un chemin de secours sans boucle (par C2) et l'installe déjà dans la table de transfert : dès que la panne est détectée, le basculement est local, sans attendre le SPF. Ici, le gain est faible face aux 300 ms de détection BFD ; il devient net sur des réseaux plus grands, où le SPF et la mise à jour de la table prennent du temps. Un LFA n'existe que si un voisin a un chemin vers la destination qui ne repasse pas par le routeur protégé (`distance(voisin, D) < distance(voisin, S) + distance(S, D)`) : dans un anneau, il y en a souvent un qui manque ; on recourt alors à Remote LFA ou à TI-LFA (lab 3.19).

## Partie 4 : la sortie BGP

### Tâche 5

```
interface Ethernet0/3                ! C1 et C2
 bfd interval 100 min_rx 100 multiplier 3
router bgp 65001
 neighbor 198.51.100.1 fall-over bfd      ! .5 sur C2
```

C1 détecte la panne (c) en 300 ms et retire ses routes eBGP. Il reste à recalculer le meilleur chemin et à reprogrammer la table de transfert pour chaque préfixe : avec une table Internet complète, cela prend des secondes.

### Tâche 6

```
router bgp 65001                     ! C1 et C2
 address-family ipv4
  bgp additional-paths install
router bgp 65001                     ! C2 seulement
 address-family ipv4
  bgp advertise-best-external
C1# show ip bgp 10.99.0.0
  64500
    198.51.100.1 from 198.51.100.1, localpref 200, valid, external, best
  64500 (backup/repair)
    10.1.255.12 (metric 20) from 10.1.255.12, localpref 100, valid, internal, backup/repair
```

PIC Edge installe un second chemin dans la table de transfert, prêt à servir dès la panne : le basculement ne dépend plus du nombre de préfixes. Mais C1 n'a de chemin de secours que si C2 lui annonce **son** chemin eBGP. Or C2 préfère le chemin par C1 (préférence 200) et n'annonce que son meilleur chemin, celui que C1 lui a appris. `bgp advertise-best-external` force C2 à annoncer son meilleur chemin **externe** en plus. Panne (c) : ≈ 300 ms.

## Partie 5 : bilan

### Tâche 7

| Panne | Avant | Après |
|---|---|---|
| (a) arrêt de G1 | ≈ 10 s | < 1 s (HSRP 250/750 ms) |
| (b) lien du cœur, côté opposé | ≈ 40 s | ≈ 0,3 s (BFD, LFA) |
| (c) lien vers ISP, côté opposé | ≈ 180 s | ≈ 0,3 s (BFD, PIC) |

Reste au-dessus d'une seconde, typiquement, le **retour** de G1 si le délai de préemption est trop court, et toute panne non détectée par BFD (une boucle de niveau 2, un routeur bloqué mais qui répond à BFD).

### Tâche 8 (papier)

NSF/GR protège contre la perte du **plan de contrôle** d'un routeur dont le plan de transfert continue de fonctionner (bascule de superviseur, redémarrage du processus) : les voisins gardent les routes pendant la reprise. BFD détecte la perte du **chemin de transfert**. Sur un routeur à double superviseur, BFD est traité par le plan de transfert (ou ses minuteurs sont assez longs pour couvrir la bascule) : il reste `up` pendant une bascule de superviseur, donc GR peut opérer ; il tombe si le lien ou le plan de transfert meurt, et la reconvergence est immédiate. Sur un routeur à un seul processeur comme ici, BFD l'emporte : un redémarrage est une panne.

## Réponses aux questions d'entretien

1. Un protocole de détection léger, indépendant des protocoles de routage, avec des intervalles de quelques dizaines de millisecondes, souvent traité en matériel ; un seul mécanisme pour tous les clients (OSPF, BGP, HSRP…), sans surcharger les protocoles de *hello* rapides.
2. Un premier délai court après un événement, puis un délai qui double à chaque événement rapproché jusqu'à un maximum, et qui revient au minimum après une période de calme.
3. Un voisin qui peut acheminer vers la destination sans renvoyer le paquet vers nous ; on l'installe à l'avance comme prochain saut de secours.
4. L'installation à l'avance d'un chemin BGP de secours dans la table de transfert ; il faut qu'un chemin de secours soit annoncé (`advertise-best-external`, *add-path*, RD distincts en MPLS).
5. Pour qu'un routeur qui redémarre ne reprenne pas le rôle actif avant d'avoir son routage.
6. BFD détecte les pannes du plan de transfert ; GR traite les pannes du plan de contrôle ; sur un routeur redondant, BFD survit à la bascule de superviseur.
