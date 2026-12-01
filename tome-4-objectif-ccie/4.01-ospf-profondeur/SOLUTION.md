# Solution · Lab 4.01 · OSPF en profondeur

> Sorties abrégées, données à titre indicatif. Configurations complètes : [`configs/solution/`](configs/solution/).

## Partie 1 : remettre l'aire 1 en état

### Tâche 1 : type de réseau incohérent

```
R2# show ip ospf database router 10.255.0.4
    Link connected to: a Transit Network
     (Link ID) Designated Router address: 10.1.24.2
R2# show ip ospf database router 10.255.0.2
    Link connected to: another Router (point-to-point)
     (Link ID) Neighboring Router ID: 10.255.0.4
```

R2 est en `point-to-point`, R4 en `broadcast`. Les temporisations sont identiques (10 s / 40 s) et aucun champ du *hello* n'est comparé sur le type de réseau : l'adjacence monte. Mais R2 décrit un lien point à point vers R4, alors que R4 décrit un lien vers un réseau de transit (dont il s'est élu DR). Le contrôle bidirectionnel du SPF échoue : aucun des deux ne calcule de route par ce lien. Correction : le même type des deux côtés. Sur un lien à deux routeurs, `point-to-point` évite l'élection et la LSA de réseau.

```
interface Ethernet0/0          ! R4
 ip ospf network point-to-point
```

La solution l'applique à tous les liens `/30` du lab.

### Tâche 2 : MTU

R5 a `ip mtu 1400`. R5 reçoit des paquets DBD annonçant une MTU de 1500, supérieure à la sienne, et les rejette : il reste en `EXSTART`, R3 en `EXCHANGE` (ou l'inverse selon le maître). Correction sur R5 : `no ip mtu`. `ip ospf mtu-ignore` ferait monter l'adjacence, mais les grosses mises à jour de LSA envoyées par R3 vers R5 resteraient perdues dès qu'elles dépassent 1400 octets : la panne serait seulement repoussée.

### Tâche 3 : adresse de transfert injoignable

```
R1# show ip ospf database external 172.16.1.0
  Advertising Router: 10.255.0.3
  LS Type: AS External Link
  Link State ID: 172.16.1.0 (External Network Number )
  Metric Type: 2 (Larger than any link state path)
  Forward Address: 10.1.56.6
  External Route Tag: 500
R1# show ip route 10.1.56.6
% Network not in table
```

R5 produit une LSA de type 7 avec l'adresse de transfert `10.1.56.6` (son prochain saut, sur une interface OSPF). L'ABR traducteur la convertit en type 5 **en conservant** l'adresse de transfert. Le traducteur est l'ABR de la NSSA dont le Router-ID est le plus élevé : R3 (`show ip ospf` : *Perform type-7/type-5 LSA translation*). R1 ne peut résoudre `10.1.56.6` : sa `distribute-list` retire `10.1.56.0/29` de sa table. Une externe dont l'adresse de transfert est injoignable n'est pas installée.

Correction sur le traducteur, sans toucher à R1 : le traducteur remplace l'adresse de transfert par `0.0.0.0`, et R1 route alors vers l'ASBR de la type 5, c'est-à-dire R3.

```
router ospf 1                  ! R3
 area 1 nssa translate type7 suppress-fa
```

Mettre cette commande sur R2 ne change rien : R2 n'est pas le traducteur. Résumer l'aire 1 (`area 1 range 10.1.0.0 255.255.0.0`) marcherait aussi (l'adresse de transfert serait résolue par le résumé), mais c'est interdit ici.

## Partie 2 : le segment de transit

### Tâche 4 : élection sans préemption

```
interface Ethernet0/0
 ip ospf priority 255     ! R1
 ip ospf priority 100     ! R2
 ip ospf priority 0       ! R3
```

L'élection n'est jamais préemptive : un DR en place le reste tant que son adjacence vit. Il faut réinitialiser les adjacences dans l'ordre : `clear ip ospf process` sur R3 (le BDR R2 devient DR, R1 devient BDR), puis sur R2 (R1 devient DR, R2 redevient BDR). Avec la priorité 0, R3 ne peut plus prendre aucun rôle.

```
R1# show ip ospf interface Ethernet0/0 | include State
  Transmit Delay is 1 sec, State DR, Priority 255
```

### Tâche 5 : `prefix-suppression`

```
interface Ethernet0/0          ! R1, R2 et R3
 ip ospf prefix-suppression
```

Sur un segment multi-accès, le préfixe est porté par la LSA de réseau du DR : c'est **sur le DR** que la commande est indispensable (il annonce alors un masque `/32` qui n'est pas installé). La mettre sur les trois routeurs garde l'effet si le DR change. Les loopbacks et `10.0.10.0/24` restent annoncés ; un `traceroute` affiche toujours les adresses `10.0.123.x` (adresses source des messages ICMP), mais on ne peut plus les joindre de loin.

## Partie 3 : l'aire 2

### Tâche 6 : GRE dans l'aire 0

R4 a des interfaces dans les aires 1 et 2, mais pas dans l'aire 0 : il n'est pas un vrai ABR, ne produit aucune LSA de type 3 entre ses aires, et l'aire 2 reste isolée. Un lien virtuel traverse une aire de transit qui doit porter toute la base (types 4 et 5) : il est interdit à travers une aire stub ou NSSA. Il reste à étendre l'aire 0 jusqu'à R4 par un tunnel.

```
interface Tunnel0              ! R2
 ip address 10.0.24.1 255.255.255.252
 tunnel source Ethernet0/1
 tunnel destination 10.1.24.2
 ip ospf network point-to-point
 ip ospf 1 area 0
interface Tunnel0              ! R4
 ip address 10.0.24.2 255.255.255.252
 tunnel source Ethernet0/0
 tunnel destination 10.1.24.1
 ip ospf network point-to-point
 ip ospf 1 area 0
```

Le piège : avec les loopbacks comme extrémités (`10.255.0.2` et `10.255.0.4`), R4 apprendrait `10.255.0.2/32` en intra-aire 0 **par le tunnel**, route préférée à l'inter-aire par l'aire 1, quel que soit le coût. Le tunnel tomberait (`%TUN-5-RECURDOWN`), remonterait, retomberait. Les adresses du lien direct (`10.1.24.0/30`, connecté des deux côtés) n'ont pas ce problème.

```
R6# show ip route 10.0.10.0
Routing entry for 10.0.10.0/24
  Known via "ospf 1", distance 110, metric ..., type inter area
```

### Tâche 7 : le nouvel ABR devient traducteur

R4 est maintenant un ABR de la NSSA, avec le Router-ID le plus élevé (`10.255.0.4`) : il devient le traducteur, sans `suppress-fa`, et l'adresse de transfert `10.1.56.6` réapparaît dans les types 5. R1 perd de nouveau le partenaire. Deux corrections robustes :

- forcer le rôle du traducteur : `area 1 nssa translate type7 always suppress-fa` sur R3 (le bit Nt dans sa LSA de routeur fait taire les autres candidats) ; c'est le choix de la solution ;
- ou mettre `suppress-fa` sur **tous** les ABR de l'aire 1, quel que soit le traducteur élu.

## Partie 4 : sécurité et filtrage

### Tâche 8 : HMAC-SHA-256

```
key chain OSPF-AIRE0
 key 1
  key-string Ospf!CCIE2026
  cryptographic-algorithm hmac-sha-256
interface Ethernet0/0          ! R1, R2, R3
 ip ospf authentication key-chain OSPF-AIRE0
interface Tunnel0              ! R2 et R4
 ip ospf authentication key-chain OSPF-AIRE0
```

`area 0 authentication` ne propose que le texte clair et MD5 : le SHA passe par une chaîne de clés sur chaque interface. L'adjacence oubliée est celle du **tunnel**, qui appartient à l'aire 0 ; et R4, qui n'avait rien dans l'aire 0 avant la tâche 6, a besoin lui aussi de la chaîne de clés.

```
R1# show ip ospf interface Ethernet0/0 | include auth|Key
  Cryptographic authentication enabled
    Sending SA: Key 1, Algorithm HMAC-SHA-256 - key chain OSPF-AIRE0
```

### Tâche 9 : filtrage de type 3 sur tous les ABR

```
ip prefix-list PL-SANS-AIRE2 seq 5 deny 10.2.0.0/16 le 32
ip prefix-list PL-SANS-AIRE2 seq 10 deny 10.255.0.6/32
ip prefix-list PL-SANS-AIRE2 seq 20 permit 0.0.0.0/0 le 32
router ospf 1                  ! R2, R3 et R4
 area 1 filter-list prefix PL-SANS-AIRE2 in
```

Un filtre sur R4 seul empêche ses propres LSA de type 3 d'entrer dans l'aire 1, mais R2 et R3 reçoivent les préfixes de l'aire 2 par l'aire 0 et les réinjectent dans l'aire 1 : il faut filtrer sur chaque ABR de l'aire 1. Conséquence : R5 n'a plus de route vers l'aire 2, donc les réponses du partenaire vers l'aire 2 n'ont pas de chemin. C'est cohérent avec l'exigence : le partenaire ne doit ni connaître ni joindre l'aire 2.

### Tâche 10 : *totally NSSA* (papier)

- R5 recevrait une route par défaut de type 3 de chaque ABR configuré avec `no-summary` (et plus aucune autre type 3) ;
- les externes du partenaire continueraient d'être traduites vers l'aire 0 (le `no-summary` ne bloque que les types 3 vers l'aire 1) ;
- R4 est aussi ABR de l'aire 1 : sans `no-summary` sur R4, il continuerait d'injecter ses types 3 dans l'aire 1, et l'aire ne serait « totalement » NSSA que sur le papier ; il faudrait la commande sur R2, R3 **et** R4 ;
- le filtrage de la tâche 9 deviendrait inutile pour les préfixes de l'aire 2… mais la route par défaut permettrait à R5 de joindre l'aire 2 : l'exigence « le partenaire ne doit pas joindre l'aire 2 » ne serait plus tenue par le routage, il faudrait une ACL.

## Partie 5 : exploitation

### Tâche 11

```
R4(config)#interface Ethernet0/1
R4(config-if)# ip ospf ttl-security hops 1
R5(config)#interface Ethernet0/1
R5(config-if)# ip ospf ttl-security hops 1
```

Avec GTSM (RFC 5082), les paquets OSPF sont émis avec un TTL de 255 et ne sont acceptés que si le TTL reçu est au moins `255 - hops` (ici 254) : un paquet forgé depuis un routeur distant arrive forcément avec un TTL plus bas, et il est jeté avant même d'être authentifié. Si un seul côté est configuré, il accepte les hellos de l'autre (TTL 255 par défaut sur IOS récent, à vérifier avec `debug ip ospf hello`), mais l'inverse n'est pas garanti sur toutes les versions : on configure toujours les deux côtés en même temps. Sur un lien point à point, un attaquant devrait être physiquement sur le lien, où il pourrait de toute façon tout faire : la protection vise surtout les segments partagés et les interconnexions ; les politiques la demandent partout par uniformité, et parce qu'elle ne coûte rien.

### Tâche 12

```
R4(config)#router ospf 1
R4(config-router)# shutdown
```

L'arrêt gracieux fait trois choses, dans l'ordre : R4 réémet sa LSA de routeur avec une métrique maximale (65535) sur tous ses liens de transit, envoie des hellos vides (sans voisins) pour que les adjacences tombent proprement, puis purge ses LSA. Sur R2, `show ip ospf database router 10.255.0.4` montre d'abord les métriques à 65535, puis la LSA disparaît (âge 3600) ; les routes par R4 basculent vers les autres chemins **avant** la perte des adjacences, sans trou noir. `no shutdown` relance tout. `ip ospf shutdown` sur une interface fait la même chose pour cette interface seule : utile pour retirer un lien de production avant de le débrancher.

### Tâche 13

```
R2(config)#router ospf 1
R2(config-router)# max-metric router-lsa on-startup 120
```

(Idem sur R3.) Pendant 120 secondes après le démarrage, les liens de **transit** sont annoncés avec une métrique de 65535 : les autres routeurs ne passent plus par R3 (ils le contournent), mais le joignent toujours et R3 reçoit toute la base. Les liens *stub* (loopbacks, réseaux terminaux) gardent leur métrique normale, sauf si l'on ajoute `include-stub`. `show ip ospf` affiche `Originating router-LSAs with maximum metric, Time remaining: ...`. Variante : `on-startup wait-for-bgp`, qui attend la convergence BGP (600 s au maximum) : c'est le cas d'usage réel, un routeur de bordure qui annonce une route par défaut avant d'avoir ses routes BGP.

### Tâche 14

```
router ospf 1
 timers throttle spf 50 200 5000
 timers throttle lsa 50 200 5000
 timers lsa arrival 100
```

Sur R1, R2 et R3. Les trois valeurs sont le délai initial, le délai d'attente suivant (doublé à chaque événement rapproché) et le délai maximal : un événement isolé déclenche un SPF en 50 ms ; une rafale d'événements fait monter l'attente jusqu'à 5 s, ce qui protège le CPU. `timers lsa arrival` doit rester inférieur au délai d'attente de génération des LSA (`throttle lsa` du voisin), sinon des LSA légitimes sont ignorées. Trop court, on calcule un SPF à chaque battement d'un lien instable (*flapping*) et on consomme le CPU de tout le domaine ; c'est pour cela que les valeurs par défaut (5 s / 10 s) sont si prudentes, et qu'on les abaisse seulement avec BFD et des liens stables (lab 4.13).

## Réponses aux questions d'entretien

1. Type 1 (routeur) et type 2 (réseau, produit par le DR) : dans leur aire. Type 3 (résumé) : produit par les ABR entre aires. Type 4 (ASBR) : produit par les ABR pour joindre un ASBR d'une autre aire. Type 5 (externe) : dans tout le domaine sauf les aires stub et NSSA. Type 7 : externe dans une NSSA, traduite en type 5 par un ABR.
2. C'est l'adresse vers laquelle router le trafic à destination de l'externe, à la place de l'ASBR. Elle est renseignée quand le prochain saut de l'ASBR est sur une interface OSPF de type diffusion (type 5), et presque toujours en type 7. Elle doit être joignable par une route OSPF interne.
3. Parmi les ABR de la NSSA, celui de Router-ID le plus élevé. `area X nssa translate type7 always` force le rôle (bit Nt).
4. Le lien virtuel suppose que l'aire de transit porte toute la base, types 4 et 5 compris ; une aire stub ou NSSA ne les porte pas.
5. Type de réseau : voisins `FULL` mais routes absentes (LSA incohérentes), ou adjacence qui oscille si les temporisations diffèrent. MTU : voisins bloqués en `EXSTART`/`EXCHANGE`.
6. `prefix-suppression` garde l'adjacence et le calcul SPF, mais n'annonce plus le préfixe de transit ; `passive-interface` annonce le préfixe sans former d'adjacence ; un filtrage de type 3 agit sur un ABR, entre aires, et ne retire rien à l'intérieur de l'aire.
