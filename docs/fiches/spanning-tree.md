# Fiche · Spanning Tree (Rapid PVST+, MST, protections)

> Retour à [l'index des fiches](README.md).

## L'essentiel

- But : une topologie **sans boucle** par VLAN (PVST+) ou par instance (MST) en bloquant des ports. Élection : racine = BID le plus bas (priorité 32768 + VLAN, puis MAC) ; sur chaque switch un **port racine** (meilleur coût vers la racine, puis BID émetteur, puis port ID émetteur) ; sur chaque segment un **port désigné**.
- Coûts (courte échelle) : 10 Mb = 100, 100 Mb = 19, 1 Gb = 4, 10 Gb = 2. Longue échelle (`spanning-tree pathcost method long`, défaut en MST) : 1 Gb = 20 000.
- Rapid PVST+ (802.1w) : états `discarding` / `learning` / `forwarding` ; rôles racine, désigné, **alternatif**, **secours** ; convergence par proposition/accord sur les liens **point à point** ; *edge* = PortFast.
- MST (802.1s) : une région = nom + révision + table VLAN→instance identiques ; IST (instance 0) + instances ; CIST relie les régions et les domaines PVST+. Hors région, on voit la région comme un seul switch.
- Temporisateurs 802.1D : Hello 2 s, Forward delay 15 s, Max age 20 s (20 + 2 × 15 = 50 s de convergence) ; en RSTP, 3 Hello manqués = 6 s pour déclarer un voisin perdu.
- Protections : **PortFast** (ports d'extrémité) + **BPDU Guard** (err-disable si BPDU reçue) ; **Root Guard** (sur les ports vers l'accès : refuse une racine supérieure, `root inconsistent`) ; **Loop Guard** (un port qui cesse de recevoir des BPDU reste bloqué, `loop inconsistent`) ; **UDLD** (lien unidirectionnel, fibre) ; **BPDU Filter** (à éviter, désactive STP).
- Changement de topologie (TCN) : vide les tables MAC → pics de diffusion inconnue ; les ports *edge* n'en génèrent pas (d'où PortFast partout en extrémité).

## Ordre de configuration

```
spanning-tree mode rapid-pvst
spanning-tree vlan 10,20 priority 4096        ! cœur 1 (ou root primary)
spanning-tree vlan 10,20 priority 8192        ! cœur 2
spanning-tree portfast bpduguard default      ! global, s'applique aux ports edge
interface range e0/1 - 3
 spanning-tree portfast
interface range e1/0 - 1                       ! vers les switches d'accès
 spanning-tree guard root
interface range e2/0 - 1                       ! liens inter-cœurs, fibre
 spanning-tree guard loop
 udld port aggressive
errdisable recovery cause bpduguard
errdisable recovery interval 300
! MST
spanning-tree mode mst
spanning-tree mst configuration
 name NETCORP
 revision 1
 instance 1 vlan 10,30
 instance 2 vlan 20,40
spanning-tree mst 1 priority 4096
spanning-tree mst 2 priority 8192
```

## Vérifier

| Commande | Bon signe |
|---|---|
| `show spanning-tree vlan 10` | racine attendue (`This bridge is the root` sur le cœur), rôles/états cohérents, un seul port `Altn BLK` par boucle |
| `show spanning-tree root` | même racine sur tous les switches pour un VLAN ; `Root Cost` croissant en s'éloignant |
| `show spanning-tree summary` | mode, protections activées, nombre de ports par état |
| `show spanning-tree interface e0/0 detail` | type de lien (`point-to-point`), *edge*, BPDU envoyées/reçues (reçues **0** sur un port edge sain) |
| `show spanning-tree inconsistentports` | vide ; sinon Root/Loop Guard travaille |
| `show spanning-tree mst configuration` [`digest`] | nom, révision, digest **identiques** sur tous les membres de la région |
| `show interfaces status err-disabled` | vide |

## Dépanner en cinq questions

1. **Mauvaise racine ?** Priorité par défaut partout → MAC la plus basse gagne (souvent un vieux switch d'accès). Fixe les priorités sur les cœurs, Root Guard vers l'accès.
2. **Tempête / CPU 100 % / MAC qui sautent ?** Boucle : un port edge relié à un switch sans BPDU Guard, un hub, un EtherChannel mal formé (`on` d'un seul côté), BPDU Filter. `show mac address-table | include <MAC>` sur un port qui change.
3. **Port err-disabled ?** `show errdisable recovery`, `show interfaces status err-disabled`, cause (bpduguard, udld, psecure). Corriger la cause **avant** `shutdown`/`no shutdown`.
4. **Convergence lente (30–50 s) ?** Mode PVST+ (non rapide) quelque part, lien `shared` (half-duplex), port non edge vers un hôte.
5. **MST : deux régions au lieu d'une ?** Un VLAN mappé différemment, une révision différente, un nom avec une majuscule. Compare les digests.

## Dans le workbook

<!-- labgen:fiche-labs:start -->
- [0.03 · Analyser le trafic avec Wireshark](../../tome-0-fondations/0.03-wireshark/)
- [1.03 · Spanning Tree : Rapid PVST+ et protections](../../tome-1-ccna/1.03-rapid-pvst/)
- [1.17 · Ports d'extrémité et téléphonie IP](../../tome-1-ccna/1.17-ports-telephonie/)
- [NC.01 · NetCorp 01 : le premier bureau de Lyon](../../fil-rouge-netcorp/netcorp-01-premier-bureau/)
- [NC.02 · NetCorp 02 : la croissance](../../fil-rouge-netcorp/netcorp-02-la-croissance/)
- [2.02 · MST : région, instances et interopérabilité avec Rapid PVST+](../../tome-2-ccnp/2.02-mst/)
- [2.03 · Spanning tree : optimisation, protections et dépannage](../../tome-2-ccnp/2.03-protections-stp/)
- [2.04 · Campus : HSRP avec suivi IP SLA, VRRPv3 et GLBP](../../tome-2-ccnp/2.04-campus-fhrp/)
- [4.09 · Commutation en profondeur : région MST, frontière avec Rapid PVST+, EtherChannel et protections](../../tome-4-objectif-ccie/4.09-commutation-mst-pvst/)
<!-- labgen:fiche-labs:end -->
