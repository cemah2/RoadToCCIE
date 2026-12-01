# Fiche · Multicast (IGMP, PIM, RP, SSM, bidir, IPv6)

> Retour à [l'index des fiches](README.md).

## L'essentiel

- Adresses : 224.0.0.0/4 ; 224.0.0.x lien-local (jamais routé : 224.0.0.5/6 OSPF, .9 RIP, .10 EIGRP, .13 PIM, .18 VRRP, .22 IGMPv3) ; **232/8 SSM** ; 239/8 privé ; MAC = `01:00:5e` + 23 bits (32 adresses IP partagent une MAC).
- **IGMP** (hôte ↔ routeur) : v2 (join/leave, *querier* = plus petite IP), v3 (sources incluses/exclues, requis pour SSM). **IGMP snooping** sur les switches : apprend les ports récepteurs via les rapports et les ports *mrouter* via les Query/PIM ; sans routeur, il faut un **querier** sur le VLAN.
- **PIM-SM** : arbre **partagé** `(*,G)` enraciné au **RP**, puis bascule sur l'arbre de **source** `(S,G)` (SPT) dès le premier paquet (`ip pim spt-threshold infinity` pour rester sur le RP). La source s'enregistre auprès du RP (*Register* unicast du DR de la source) ; le RP envoie un `(S,G)` join vers la source puis *Register-Stop*.
- **RPF** : un paquet multicast n'est accepté que s'il arrive par l'interface de la **meilleure route unicast vers la source** (ou vers le RP pour `(*,G)`). `show ip rpf <source>`, `ip mroute` statique, MBGP pour corriger.
- Distribution du RP : **statique** (`ip pim rp-address`, partout), **Auto-RP** (Cisco : *candidate RP* 224.0.1.39, *mapping agent* 224.0.1.40, `ip pim autorp listener`), **BSR** (standard : *candidate BSR* + *candidate RP*, inondé saut par saut). **Anycast RP** (même adresse de loopback sur deux RP) + **MSDP** entre eux pour partager les sources actives ; MSDP aussi entre domaines.
- **SSM** : pas de RP, l'hôte demande `(S,G)` en IGMPv3 ; `ip pim ssm default` (232/8) ; `ip igmp ssm-map` pour les hôtes v2.
- **PIM bidir** : arbre partagé bidirectionnel, pas d'état `(S,G)`, un **DF** élu par lien ; pour beaucoup de sources/récepteurs (bourse, télé) ; `ip pim bidir-enable` partout, RP déclaré `bidir`.
- Dense (PIM-DM) : inondation puis élagage ; à connaître, à ne pas déployer. **Sparse-dense** : secours pour Auto-RP.
- **IPv6** : MLDv1/v2 (ICMPv6), PIMv6 (`ipv6 multicast-routing`, `ipv6 pim rp-address`), RP embarqué (*embedded RP*), adresses ff0X::/8 (ff02 lien, ff05 site, ff0e global ; ff3X::/32 SSM).
- Drapeaux `show ip mroute` : `S` sparse, `C` connecté, `L` local, `P` élagué, `T` SPT, `J` join SPT, `F` register, `B` bidir, `s` SSM, `I` SSM reçu ; **IIF** (RPF) et **OIL** (liste de sortie, `Null` = personne).

## Modèle

```
ip multicast-routing [distributed]
interface range e0/0 - 2, Loopback0
 ip pim sparse-mode
! RP statique
ip pim rp-address 10.0.255.1 [ACL-GROUPES] [override]
! ou BSR
ip pim bsr-candidate Loopback0
ip pim rp-candidate Loopback0 group-list ACL-GROUPES
! ou Auto-RP
ip pim send-rp-announce Loopback0 scope 16 group-list ACL-GROUPES
ip pim send-rp-discovery Loopback0 scope 16
ip pim autorp listener
! anycast RP
interface Loopback1
 ip address 10.0.255.99 255.255.255.255
 ip pim sparse-mode
ip msdp peer 10.0.255.2 connect-source Loopback0
ip msdp originator-id Loopback0
! SSM
ip pim ssm default
! récepteur de test
interface e0/1
 ip igmp join-group 239.1.1.1 [source 10.1.1.10]
! switch
ip igmp snooping
ip igmp snooping vlan 20 querier address 192.168.20.254
! IPv6
ipv6 multicast-routing
ipv6 pim rp-address 2001:db8:ffff::1
```

## Vérifier

| Commande | Bon signe |
|---|---|
| `show ip pim neighbor` | un voisin par lien PIM ; `show ip pim interface` : mode, DR |
| `show ip pim rp mapping` | le RP attendu pour le groupe, source (static/BSR/Auto-RP), sur **tous** les routeurs |
| `show ip mroute [G]` | `(*,G)` avec IIF vers le RP et OIL non nulle ; `(S,G)` avec drapeau `T` après trafic ; compteurs `show ip mroute count` |
| `show ip rpf 10.1.1.10` | interface RPF = celle par laquelle le flux arrive |
| `show ip igmp groups [detail]` / `show ip igmp interface` | groupes joints, version, querier |
| `show ip igmp snooping groups` / `… mrouter` / `… querier` (switch) | ports récepteurs, port mrouter, querier élu |
| `show ip msdp peer` / `show ip msdp sa-cache` | pair `Up`, sources actives échangées |
| `mtrace 10.1.1.10 239.1.1.1` / `ping 239.1.1.1` depuis la source | réponses des récepteurs |
| `show ipv6 mroute`, `show ipv6 pim neighbor`, `show ipv6 mld groups` | équivalents IPv6 |

## Dépanner en cinq questions

1. **Aucune route `(*,G)` ?** Pas de récepteur (IGMP join), pas de RP connu (`rp mapping` vide), PIM absent sur l'interface des récepteurs.
2. **`(*,G)` OK, `(S,G)` jamais créé ?** La source ne s'enregistre pas : PIM absent sur l'interface de la source ou sur le chemin DR→RP, `Register` filtré, RP différent côté source (RP incohérent).
3. **Flux qui arrive au routeur mais OIL = Null / compteurs RPF failed ?** Échec RPF : chemin asymétrique → `ip mroute` ou corrige l'unicast ; interface sans `pim sparse-mode`.
4. **Flux coupé après quelques minutes sur un VLAN ?** IGMP snooping sans querier (entrées expirées) ; SPT bascule vers un chemin sans PIM.
5. **Marche avec RP statique, pas avec Auto-RP/BSR ?** 224.0.1.39/40 non diffusés (pas de `autorp listener`), `scope`/TTL, BSR filtré par une frontière (`ip pim bsr-border`), ACL `group-list` qui exclut le groupe.

## Dans le workbook

<!-- labgen:fiche-labs:start -->
- [2.25 · Multicast : IGMP, PIM-SM, RPF et SSM](../../tome-2-ccnp/2.25-multicast/)
- [3.08 · VXLAN en flood and learn : multicast et réplication à la source](../../tome-3-ccie/3.08-vxlan-flood-learn/)
- [4.05 · Multicast avancé : BSR, Auto-RP, SSM, MSDP et MBGP entre deux domaines](../../tome-4-objectif-ccie/4.05-multicast-avance/)
- [4.22 · Multicast : IGMP snooping et querier, filtres, PIM bidirectionnel, chemins multiples et PIMv6](../../tome-4-objectif-ccie/4.22-multicast-l2-bidir-ipv6/)
<!-- labgen:fiche-labs:end -->
