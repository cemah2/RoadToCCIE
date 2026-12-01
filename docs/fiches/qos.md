# Fiche · QoS

> Retour à [l'index des fiches](README.md).

## L'essentiel

- Quatre outils : **classification** (`class-map` : ACL, DSCP, protocole NBAR, VLAN/CoS), **marquage** (`set dscp`, `set cos`, `set precedence`, `set mpls experimental`), **ordonnancement / gestion de congestion** (`priority` LLQ, `bandwidth`, `bandwidth remaining percent`, `fair-queue`), **conditionnement** (`police` jette ou remarque, `shape` retarde et lisse). Plus l'évitement de congestion (WRED, `random-detect dscp-based`).
- Modèle MQC : `class-map` → `policy-map` → `service-policy {input|output}` sur l'interface (ou `control-plane`, ou en enfant d'une autre policy).
- Marques : **DSCP** (6 bits : EF 46 voix ; AF41/42/43 vidéo ; AF31 signalisation ; AF21 données critiques ; CS6 routage ; CS0/BE défaut), **CoS** 802.1p (3 bits, uniquement sur trunk), **EXP** MPLS (3 bits). AFxy : x = classe (file), y = probabilité de rejet (1 faible, 3 forte).
- **Frontière de confiance** : marquer au plus près de la source (téléphone IP : `trust device cisco-phone`), remarquer tout le reste en entrée du réseau ; ne jamais faire confiance à un PC.
- **LLQ** : une seule file prioritaire (ou deux niveaux), **policée** à sa bande passante en congestion ; dimensionner voix ≈ 33 % max, le reste en `bandwidth remaining percent` pour que `class-default` conserve sa part.
- **QoS hiérarchique** (HQoS) : parent `shape average <débit opérateur>` (crée la congestion artificielle) → enfant avec LLQ/bandwidth. Indispensable sur toute interface plus rapide que le lien réel (Internet, tunnel, sous-interface).
- Policer : CIR, Bc (rafale), Be ; `conform`/`exceed`/`violate` actions ; mono-débit (RFC 2697) ou bi-débit (RFC 4115/2698). Bc ≈ CIR × 1,5 ms minimum pour TCP (ou CIR/8 en octets).
- Tunnels : `qos pre-classify` pour classer sur l'en-tête **interne** après chiffrement ; le ToS est copié par défaut vers l'en-tête externe (GRE/IPsec), donc le marquage DSCP fonctionne à travers.
- Switches Catalyst : modèle **MQC** (9000) avec files matérielles (`queue-buffers`, `priority level 1`) ; anciens : `mls qos`, `srr-queue`. `auto qos` pour démarrer, puis lire ce qu'il a généré.
- Mesurer : IP SLA `udp-jitter` (gigue, perte, MOS), `show policy-map interface` (compteurs par classe), NBAR `show ip nbar protocol-discovery`.

## Modèle (frontière + HQoS sur WAN 20 Mb/s)

```
class-map match-any CM-VOIX
 match dscp ef
class-map match-any CM-VIDEO
 match dscp af41 af42 af43
class-map match-any CM-CRITIQUE
 match access-group name ACL-ERP
class-map match-any CM-ROUTAGE
 match dscp cs6
! marquage en entrée du LAN
policy-map PM-MARQUAGE
 class CM-VOIX
  set dscp ef
 class CM-CRITIQUE
  set dscp af21
 class class-default
  set dscp default
! ordonnancement enfant
policy-map PM-WAN-ENFANT
 class CM-VOIX
  priority percent 30
 class CM-ROUTAGE
  bandwidth percent 5
 class CM-VIDEO
  bandwidth remaining percent 30
  random-detect dscp-based
 class CM-CRITIQUE
  bandwidth remaining percent 30
 class class-default
  bandwidth remaining percent 40
  fair-queue
  random-detect
! parent : lissage au débit opérateur
policy-map PM-WAN-PARENT
 class class-default
  shape average 20000000
  service-policy PM-WAN-ENFANT
interface e0/0
 service-policy input PM-MARQUAGE
interface e0/1
 service-policy output PM-WAN-PARENT
interface Tunnel0
 qos pre-classify
```

## Vérifier

| Commande | Bon signe |
|---|---|
| `show policy-map interface e0/1 [output]` | compteurs `packets`/`bytes` qui montent dans les **bonnes** classes ; `queue depth`/`drops` nuls hors congestion ; `shape` : `target rate` juste |
| `show class-map` / `show policy-map` | hiérarchie correcte ; une seule `priority` |
| `show ip nbar protocol-discovery` (si NBAR) | applications reconnues |
| Capture Wireshark en sortie | champ DSCP de l'en-tête IP = marque attendue (ex. EF pour RTP) |
| `show ip sla statistics` (udp-jitter) | gigue < 30 ms, perte 0 %, MOS > 4 pendant une charge |
| `show interfaces e0/1` | `output drops` stables ; `Total output drops` qui montent = congestion non gérée |
| `show mls qos interface` / `show platform hardware fed switch active qos queue stats` (Catalyst) | confiance, files, rejets |

## Dépanner en cinq questions

1. **Aucune classe ne compte ?** `service-policy` appliqué dans le mauvais sens / sur la mauvaise interface ; classification sur une marque absente (pas de marquage amont, DSCP remis à 0 par un switch).
2. **Voix hachée malgré la LLQ ?** Pas de congestion vue par le routeur (interface plus rapide que le lien réel) → HQoS avec `shape` ; `priority` trop faible et policée.
3. **Tout va dans `class-default` ?** ACL de classification fausse, `match-all` au lieu de `match-any`, DSCP perdu dans un tunnel sans `pre-classify`.
4. **Rejets massifs après un `police` ?** Bc trop petit ; action `drop` au lieu de `set-dscp-transmit` pour les dépassements.
5. **QoS « sans effet » sur un switch ?** Pas de confiance en entrée (`trust`), tables CoS→DSCP par défaut, politique entrante qui remarque.

## Dans le workbook

<!-- labgen:fiche-labs:start -->
- [1.17 · Ports d'extrémité et téléphonie IP](../../tome-1-ccna/1.17-ports-telephonie/)
- [2.24 · QoS : classification, marquage, files d'attente et lissage](../../tome-2-ccnp/2.24-qos/)
- [3.01 · ASAv : interfaces, niveaux de sécurité, NAT et politiques](../../tome-3-ccie/3.01-asav-nat-politiques/)
- [3.14 · SD-WAN Cisco : groupes de configuration, accès Internet local et QoS](../../tome-3-ccie/3.14-sdwan-config-groups-dia-qos/)
- [4.07 · QoS de bout en bout : frontière de confiance, marquage, QoS hiérarchique sur tunnel et mesure par IP SLA](../../tome-4-objectif-ccie/4.07-qos-bout-en-bout/)
<!-- labgen:fiche-labs:end -->
