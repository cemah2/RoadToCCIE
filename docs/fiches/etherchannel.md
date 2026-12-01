# Fiche · EtherChannel

> Retour à [l'index des fiches](README.md).

## L'essentiel

- Agrège 2 à 8 liens en une interface logique `Port-channelN` : plus de bande passante **par flux agrégé** (pas par flux individuel), redondance sans STP entre les membres, STP voit un seul lien.
- Trois modes : **LACP** (802.3ad, `active`/`passive`, standard, préférer), **PAgP** (Cisco, `desirable`/`auto`), **statique** (`on`, aucun contrôle : boucle si l'autre côté n'est pas aussi `on`).
- Combinaisons qui montent : active+active, active+passive, desirable+desirable, desirable+auto, on+on. Jamais passive+passive ni auto+auto.
- Cohérence des membres : vitesse, duplex, mode (access/trunk), VLAN access ou natif, liste de VLAN autorisés, `switchport` ou `no switchport`. Un membre incohérent est **suspendu** (`s`).
- Répartition de charge par hachage (`port-channel load-balance src-dst-ip` conseillé) : un seul flux = un seul lien ; tester avec plusieurs flux ou plusieurs hôtes.
- L2 : le port-channel est en trunk ou access ; L3 : `no switchport` sur les membres **puis** adresse IP sur le port-channel.
- LACP : `lacp rate fast` (1 s au lieu de 30 s) ; `port-channel min-links` ; `lacp max-bundle` + priorités pour des liens en secours chaud.
- Multi-châssis : vPC (NX-OS), StackWise Virtual (Catalyst) : le port-channel s'étend sur deux châssis, le côté distant voit un seul switch.

## Ordre de configuration

```
interface range e0/0 - 1
 shutdown
 switchport trunk encapsulation dot1q
 switchport mode trunk
 channel-group 1 mode active         ! crée Port-channel1
 no shutdown
interface port-channel 1
 switchport mode trunk
 switchport trunk allowed vlan 10,20,99
 switchport trunk native vlan 99
! L3
interface range e0/2 - 3
 no switchport
 channel-group 2 mode active
interface port-channel 2
 ip address 10.1.1.1 255.255.255.252
port-channel load-balance src-dst-ip
```

Ordre conseillé : `shutdown` des membres → configuration identique des membres → `channel-group` → configuration de l'interface logique → `no shutdown` → `show etherchannel summary`.

## Vérifier

| Commande | Bon signe |
|---|---|
| `show etherchannel summary` | `Po1(SU)` (S = L2, R = L3, U = up) et membres `(P)` ; pas de `(s)` suspendu, `(D)` down, `(I)` individuel |
| `show etherchannel port-channel` | protocole LACP/PAgP, nombre de ports en bundle |
| `show lacp neighbor` / `show pagp neighbor` | voisin vu sur chaque membre, même *system ID* pour tous |
| `show interfaces port-channel 1` | bande passante = somme ; `show interfaces trunk` liste `Po1` et non les membres |
| `show spanning-tree vlan 10` | un seul port `Po1` dans la liste, pas les membres |
| `show etherchannel load-balance` | méthode voulue |

## Dépanner en cinq questions

1. **Port-channel `SD` (down) ?** Modes incompatibles (auto/auto, passive/passive), membres `shutdown`, un côté en `on`.
2. **Un membre `(s)` ou `(I)` ?** Incohérence de configuration (`show etherchannel detail` ou `%EC-5-CANNOT_BUNDLE2` dans les journaux). Corrige sur le membre, ou supprime puis recrée le channel-group.
3. **Boucle / MAC flapping avec mode `on` ?** L'autre côté n'est pas agrégé : STP voit deux liens parallèles d'un côté et un seul de l'autre. Passe en LACP.
4. **Débit non doublé ?** Un seul flux ; méthode de hachage (`src-mac` avec un seul émetteur = un seul lien).
5. **Après un changement de VLAN natif ou de liste autorisée, tout tombe ?** Modifié sur un membre et non sur le port-channel ; applique sur `interface port-channel`.

## Dans le workbook

<!-- labgen:fiche-labs:start -->
- [1.04 · EtherChannel : LACP, PAgP et statique, en L2 et en L3](../../tome-1-ccna/1.04-etherchannel/)
- [NC.01 · NetCorp 01 : le premier bureau de Lyon](../../fil-rouge-netcorp/netcorp-01-premier-bureau/)
- [2.04 · Campus : HSRP avec suivi IP SLA, VRRPv3 et GLBP](../../tome-2-ccnp/2.04-campus-fhrp/)
- [4.09 · Commutation en profondeur : région MST, frontière avec Rapid PVST+, EtherChannel et protections](../../tome-4-objectif-ccie/4.09-commutation-mst-pvst/)
<!-- labgen:fiche-labs:end -->
