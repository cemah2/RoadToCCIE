# Fiche · IP SLA, objets suivis, routes conditionnelles et PBR

> Retour à [l'index des fiches](README.md).

## L'essentiel

- **IP SLA** : sondes actives (`icmp-echo`, `udp-jitter`, `tcp-connect`, `http`, `dns`, `icmp-jitter`) ; `frequency`, `timeout`, `threshold` ; **doit être planifiée** (`ip sla schedule N life forever start-time now`). Côté cible : un *responder* (`ip sla responder`) pour `udp-jitter`/`udp-echo`, rien pour `icmp-echo`.
- **Track** : objet qui résume un état : `track N ip sla N reachability` (joignable) ou `state` (sous le seuil), `track N interface … line-protocol` / `ip routing`, `track N ip route … reachability|metric threshold`, `track N list boolean and|or` (combinaisons), `delay down X up Y` contre le battement.
- Consommateurs d'un track : route statique (`ip route … track N`), HSRP/VRRP (`track N decrement`), PBR (`set ip next-hop verify-availability … track N`), NAT par route map, EEM (`event track N state down`), `ip local policy`.
- Double opérateur classique : sonde vers une cible **au-delà** de l'opérateur (8.8.8.8 via ISP-A, 1.1.1.1 via ISP-B) avec route /32 **forcée** par le bon lien, route par défaut suivie + flottante, NAT par route map, `clear ip nat translation` (EEM) à la bascule.
- **PBR** : route map avec `match ip address ACL` (+ `match length`) et `set ip next-hop` / `set interface` / `set ip default next-hop` (seulement si pas de route) / `set ip next-hop verify-availability` ; `ip policy route-map` sur l'interface **entrante** ; `ip local policy route-map` pour le trafic du routeur lui-même. Un paquet non apparié (ou `deny`) est routé normalement. PBR passe **avant** la table de routage.
- Usages PBR : sortie par opérateur selon la source, acheminement vers un boîtier de sécurité, routage par application (ports), contourner un tunnel pour certains flux. CEF le traite en matériel sur IOS XE, mais pas tout (`match length` en logiciel).
- Alternatives modernes : routage conditionnel BGP (`advertise-map`), SD-WAN (routage applicatif), `ip sla` + EEM pour des actions arbitraires.

## Modèle

```
ip sla 1
 icmp-echo 8.8.8.8 source-interface e0/1
 frequency 5
 timeout 1000
 threshold 500
ip sla schedule 1 life forever start-time now
track 1 ip sla 1 reachability
 delay down 10 up 30
ip route 8.8.8.8 255.255.255.255 100.64.1.1            ! la sonde sort par ISP-A, toujours
ip route 0.0.0.0 0.0.0.0 100.64.1.1 track 1
ip route 0.0.0.0 0.0.0.0 100.64.2.1 10                 ! flottante via ISP-B
! PBR : la compta sort par ISP-B tant qu'il répond
ip access-list extended ACL-COMPTA
 permit ip 10.10.30.0 0.0.0.255 any
route-map RM-PBR permit 10
 match ip address ACL-COMPTA
 set ip next-hop verify-availability 100.64.2.1 1 track 2
interface e0/0
 ip policy route-map RM-PBR
! vidange NAT à la bascule
event manager applet NAT-BASCULE
 event track 1 state any
 action 1.0 cli command "enable"
 action 2.0 cli command "clear ip nat translation *"
```

## Vérifier

| Commande | Bon signe |
|---|---|
| `show ip sla configuration 1` | cible, source, fréquence, **planifiée** |
| `show ip sla statistics 1` | `Number of successes` qui monte, `Latest operation return code: OK`, `Latest RTT` |
| `show track [brief]` | `Reachability is Up`, changements horodatés, qui l'utilise (`Tracked by: STATIC-IP-ROUTING`, `HSRP`) |
| `show ip route` | route suivie présente ; après `shutdown` du lien sondé, la flottante prend (`S*` via l'autre saut) |
| `show route-map RM-PBR` | compteurs `Policy routing matches` qui montent ; `show ip policy` : interface liée |
| `debug ip policy` (lab, avec ACL) | `policy match` / `policy rejected` par paquet |
| `traceroute` depuis une source concernée et une autre | chemins différents |

## Dépanner en cinq questions

1. **Statistiques à zéro ?** Sonde non planifiée ; `source-interface` non routable vers la cible ; responder absent (udp-jitter).
2. **Track toujours Up après coupure ?** La sonde sort par l'autre lien (pas de route /32 forcée) ; `delay` trop long ; `track … state` au lieu de `reachability`.
3. **Track Down mais pas de bascule ?** Pas de route flottante ; route suivie mal écrite ; traductions NAT existantes (`clear ip nat translation *`).
4. **PBR sans effet ?** Appliqué sur la mauvaise interface (sortante au lieu d'entrante), trafic émis par le routeur (`ip local policy`), ACL fausse, `set ip default next-hop` alors qu'une route existe.
5. **PBR envoie vers un prochain saut mort ?** Sans `verify-availability … track`, PBR ne vérifie rien ; ajoute le track (et un second prochain saut en séquence).

## Dans le workbook

<!-- labgen:fiche-labs:start -->
- [2.04 · Campus : HSRP avec suivi IP SLA, VRRPv3 et GLBP](../../tome-2-ccnp/2.04-campus-fhrp/)
- [2.11 · Deux opérateurs : IP SLA, routes suivies, NAT par route map et PBR](../../tome-2-ccnp/2.11-pbr-ipsla/)
- [2.24 · QoS : classification, marquage, files d'attente et lissage](../../tome-2-ccnp/2.24-qos/)
- [M.02 · Gérer un changement : MOP, fenêtre de maintenance, retour arrière](../../parcours-metier/m02-gerer-un-changement/)
- [4.07 · QoS de bout en bout : frontière de confiance, marquage, QoS hiérarchique sur tunnel et mesure par IP SLA](../../tome-4-objectif-ccie/4.07-qos-bout-en-bout/)
- [4.12 · Migration sans coupure : EIGRP vers OSPF, retrait d'un cœur et procédure écrite](../../tome-4-objectif-ccie/4.12-migration-sans-coupure/)
- [4.13 · Haute disponibilité et convergence : HSRP rapide, BFD, LFA et BGP PIC](../../tome-4-objectif-ccie/4.13-haute-disponibilite-convergence/)
<!-- labgen:fiche-labs:end -->
