# Solution · Lab 3.18 · L2VPN : VPWS par LDP et EVPN VPWS entre IOS XR et IOS-XE

> Sorties abrégées, données à titre indicatif ; les étiquettes réelles dépendent de l'ordre de démarrage.

## Partie 1 : VPWS entre IOS-XE (Client C)

### Tâche 1

```
! PE2
interface Ethernet0/2
 no ip address
 xconnect 172.20.255.3 300 encapsulation mpls
! PE3
interface Ethernet0/1
 no ip address
 xconnect 172.20.255.2 300 encapsulation mpls
```

Sur les versions récentes, IOS-XE peut réécrire cette commande sous la forme `l2vpn xconnect context` avec une interface `pseudowire` : c'est la même chose. Le *pseudowire* est signalé par une **session LDP ciblée** entre les deux PE (pas entre voisins directs) : l'étiquette de circuit virtuel n'a de sens que pour le PE d'en face, qui doit la recevoir directement. Elle apparaît dans `show mpls ldp neighbor` avec une découverte *Targeted Hello*.

### Tâche 2

```
PE2# show mpls l2transport vc 300 detail
Local interface: Et0/2 up, line protocol up, Ethernet up
  Destination address: 172.20.255.3, VC ID: 300, VC status: up
    Output interface: Et0/1, imposed label stack {19 21}
  Signaling protocol: LDP, peer 172.20.255.3:0 up
    MPLS VC labels: local 22, remote 21
    MTU: local 1500, remote 1500
    Remote interface description: Client C (CE-C2 e0/0), VPWS pw-id 300
  Sequencing: receive disabled, send disabled
  Control Word: On (configured: autosense)
```

Deux étiquettes : 19 (LDP, vers PE3, par P2) et 21 (le circuit, choisie par PE3). Le type de *pseudowire* est Ethernet (5) en mode port.

### Tâche 3

Oui : CE-C1 et CE-C2 deviennent voisins OSPF, comme sur un câble. PE2 ne voit **aucune** adresse IP du client, ni même ses adresses MAC : en VPWS, tout ce qui entre par le port part dans le *pseudowire*, sans apprentissage.

## Partie 2 : VPWS entre IOS XR et IOS-XE (Client D)

### Tâche 4

Le circuit reste `DOWN` : MTU différentes.

```
RP/0/RP0/CPU0:PE1# show l2vpn xconnect detail
Group CLIENT-D, XC VPWS-400, state is down; Interworking none
  AC: GigabitEthernet0/0/0/2, state is up
    MTU 1586; XC ID 0x1; interworking none
  PW: neighbor 172.20.255.2, PW ID 400, state is down ( local ready )
    MTU    1586                      1500
```

Le port avait été « préparé » avec `mtu 1600` : sur IOS XR, la MTU d'interface inclut l'en-tête Ethernet (14 octets), soit 1586 annoncés, contre 1500 sur PE2. Correction sur PE1 : `no mtu` (1514 par défaut, donc 1500 annoncés). Configuration finale :

```
interface GigabitEthernet0/0/0/2
 l2transport
l2vpn
 xconnect group CLIENT-D
  p2p VPWS-400
   interface GigabitEthernet0/0/0/2
   neighbor ipv4 172.20.255.2 pw-id 400
! PE2
interface Ethernet0/3
 xconnect 172.20.255.1 400 encapsulation mpls
```

### Tâche 5

`l2transport` transforme l'interface en circuit d'attachement de niveau 2 : elle ne fait plus de routage, on ne peut plus lui donner d'adresse IP. Pour transporter un seul VLAN, on crée une sous-interface `l2transport` avec `encapsulation dot1q`.

## Partie 3 : EVPN VPWS (Client E)

### Tâche 6

```
! PE1 (P1 : target 1 source 2)
l2vpn
 xconnect group CLIENT-E
  p2p EVPN-500
   interface GigabitEthernet0/0/0/3
   neighbor evpn evi 500 target 2 source 1
router bgp 64500
 address-family l2vpn evpn
 neighbor 172.20.255.11
  remote-as 64500
  update-source Loopback0
  address-family l2vpn evpn

RP/0/RP0/CPU0:PE1# show l2vpn xconnect
Group      XC Name     ST   Segment 1            ST   Segment 2                    ST
CLIENT-D   VPWS-400    UP   Gi0/0/0/2            UP   172.20.255.2     400         UP
CLIENT-E   EVPN-500    UP   Gi0/0/0/3            UP   EVPN 500,2,172.20.255.11     UP
```

### Tâche 7

```
RP/0/RP0/CPU0:PE1# show bgp l2vpn evpn
Route Distinguisher: 172.20.255.1:500 (default for vrf VPWS:500)
*> [1][0000.0000.0000.0000.0000][1]/120
                      0.0.0.0                                0 i
*>i[1][0000.0000.0000.0000.0000][2]/120
                      172.20.255.11                 100      0 i
```

Une route de type 1 (*Ethernet Auto-Discovery* par EVI) par extrémité : ESI nul (site raccordé à un seul PE), identifiant d'attachement (1 ou 2), et l'étiquette du service. RD et RT sont dérivés automatiquement (`<router-id>:<EVI>` et `64500:500`). La signalisation passe par **BGP**, déjà utilisé pour les autres services, et profite des réflecteurs de routes : plus de session LDP ciblée, LDP ne sert plus qu'au transport (et demain Segment Routing le remplacera, lab 3.19).

### Tâche 8

Oui, les CE sont voisins OSPF. Lien PE1–P1 coupé : le LSP de transport passe par P2 (IS-IS reconverge), la session BGP entre loopbacks survit, le service reprend après quelques pertes. Le *pseudowire* ne dépend pas d'un lien, seulement d'un LSP entre les deux PE.

## Partie 4 : sur papier

### Tâche 9

- **VPLS** (LDP, RFC 4762, ou BGP, RFC 4761) : un maillage complet de *pseudowires*, apprentissage des MAC dans le plan de données, inondation des trames inconnues et diffusion sur tous les *pseudowires*. Simple, mais peu évolutif, et sans vrai *multihoming* actif-actif.
- **EVPN multipoint** (RFC 7432) : les MAC (et IP) sont annoncées par BGP (routes de type 2), la diffusion est contrôlée (routes de type 3, réplication), la suppression ARP est possible, et le *multihoming* actif-actif est natif. C'est la technologie recommandée aujourd'hui, en MPLS comme en VXLAN (labs 3.09 et 3.10).

### Tâche 10

Avec EVPN, les deux PE déclarent le même **ESI** (*Ethernet Segment Identifier*) pour le lien du client : les routes de type 4 élisent un DF (*designated forwarder*) pour la diffusion, les routes de type 1 permettent l'*aliasing* (charge répartie sur les deux PE) et le retrait de masse (*mass withdrawal*) en cas de panne. En VPWS par LDP, un site ne peut être raccordé à deux PE qu'en actif-passif (redondance de *pseudowires*).

## Réponses aux questions d'entretien

1. Un circuit virtuel point à point qui transporte les trames d'un port (ou d'un VLAN) à travers MPLS ; les deux PE échangent l'étiquette du circuit par une session LDP ciblée, avec le même identifiant (`pw-id`).
2. L'étiquette de transport mène au PE d'en face ; l'étiquette du circuit lui dit à quel port remettre la trame.
3. Le LSP de transport (`ping mpls`), la session LDP ciblée, l'identifiant, la MTU, le type et le *control word* des deux côtés, l'état du port du client.
4. VPWS : point à point. VPLS : multipoint par maillage de *pseudowires* et apprentissage dans le plan de données. EVPN : multipoint (ou point à point) avec apprentissage dans le plan de contrôle BGP.
5. Moins de diffusion, *multihoming* actif-actif, convergence rapide, un seul plan de contrôle (BGP) pour les services de niveau 2 et 3.
6. Un mot de 4 octets après les étiquettes, qui évite qu'un équipement du cœur prenne la trame pour un paquet IP (et la répartisse mal en ECMP), et qui permet le séquencement.
