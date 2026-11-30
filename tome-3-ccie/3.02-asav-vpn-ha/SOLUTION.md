# Solution · Lab 3.02 · ASAv : VPN site à site IKEv2 et haute disponibilité

> Sorties abrégées, données à titre indicatif.

## Partie 1 : le VPN site à site

### Tâche 1 (BR)

```
crypto ikev2 proposal PROP-SIEGE
 encryption aes-cbc-256
 integrity sha256
 group 19
crypto ikev2 policy POL-SIEGE
 proposal PROP-SIEGE
crypto ikev2 keyring KR-SIEGE
 peer SIEGE
  address 203.0.113.2
  pre-shared-key Agence!2026
crypto ikev2 profile PROF-SIEGE
 match identity remote address 203.0.113.2 255.255.255.255
 authentication remote pre-share
 authentication local pre-share
 keyring local KR-SIEGE
 dpd 10 3 on-demand
crypto ipsec transform-set TS-SIEGE esp-aes 256 esp-sha256-hmac
 mode tunnel
ip access-list extended VPN-SIEGE
 permit ip 10.9.0.0 0.0.0.255 10.1.0.0 0.0.255.255
crypto map CM-SIEGE 10 ipsec-isakmp
 set peer 203.0.113.2
 set transform-set TS-SIEGE
 set pfs group19
 set ikev2-profile PROF-SIEGE
 match address VPN-SIEGE
interface Ethernet0/0
 crypto map CM-SIEGE
ip access-list extended NAT-AGENCE
 1 deny ip 10.9.0.0 0.0.0.255 10.1.0.0 0.0.255.255
```

Sur IOS, l'exclusion se fait dans l'ACL de la NAT : sans elle, le trafic vers le siège serait traduit en `198.51.100.2` et ne correspondrait plus à l'ACL de chiffrement.

### Tâche 2 (ASA1)

```
object network LAN-AGENCE
 subnet 10.9.0.0 255.255.255.0
object network LAN-SIEGE-VPN
 subnet 10.1.0.0 255.255.0.0
access-list VPN-AGENCE extended permit ip object LAN-SIEGE-VPN object LAN-AGENCE
crypto ikev2 policy 10
 encryption aes-256
 integrity sha256
 group 19
 prf sha256
 lifetime seconds 86400
crypto ikev2 enable outside
crypto ipsec ikev2 ipsec-proposal PROP-AES256
 protocol esp encryption aes-256
 protocol esp integrity sha-256
crypto map CM-OUTSIDE 10 match address VPN-AGENCE
crypto map CM-OUTSIDE 10 set peer 198.51.100.2
crypto map CM-OUTSIDE 10 set ikev2 ipsec-proposal PROP-AES256
crypto map CM-OUTSIDE 10 set pfs group19
crypto map CM-OUTSIDE interface outside
tunnel-group 198.51.100.2 type ipsec-l2l
tunnel-group 198.51.100.2 ipsec-attributes
 ikev2 remote-authentication pre-shared-key Agence!2026
 ikev2 local-authentication pre-shared-key Agence!2026
```

Le *ping* échoue et `show crypto ikev2 sa` reste vide :

```
ASA1# show xlate
ICMP PAT from inside:10.1.10.10/1 to outside:203.0.113.2/1 flags ri idle 0:00:02 timeout 0:00:30
ASA1# packet-tracer input inside icmp 10.1.10.10 8 0 10.9.0.10 detailed
Phase: 3  Type: NAT  Result: ALLOW
  object network LAN-SIEGE
   nat (inside,outside) dynamic interface
  Dynamic translate 10.1.10.10/1 to 203.0.113.2/1
...
Action: allow
```

La PAT s'applique avant le chiffrement : le paquet devient `203.0.113.2 → 10.9.0.10`, ne correspond plus à `VPN-AGENCE`, part en clair vers INET, qui n'a pas de route vers `10.9.0.0/24`.

### Tâche 3

```
nat (inside,outside) source static LAN-SIEGE-VPN LAN-SIEGE-VPN destination static LAN-AGENCE LAN-AGENCE no-proxy-arp route-lookup

ASA1# show crypto ikev2 sa
IKEv2 SAs:
Session-id:1, Status:UP-ACTIVE, IKE count:1, CHILD count:1
Tunnel-id                 Local                                  Remote     Status   Role
 21455331         203.0.113.2/500                     198.51.100.2/500      READY  INITIATOR
      Encr: AES-CBC, keysize: 256, Hash: SHA256, DH Grp:19, Auth sign: PSK, Auth verify: PSK
Child sa: local selector  10.1.0.0/0 - 10.1.255.255/65535
          remote selector 10.9.0.0/0 - 10.9.0.255/65535

ASA1# show crypto ipsec sa | include pkts
    #pkts encaps: 4, #pkts encrypt: 4, #pkts digest: 4
    #pkts decaps: 4, #pkts decrypt: 4, #pkts verify: 4
```

Une traduction « identique » (*identity NAT*) en section 1 l'emporte sur la PAT de la section 2 : l'adresse reste `10.1.10.10`. Elle doit être **manuelle**, car elle dépend de la **destination** (seulement vers l'agence), ce qu'une NAT d'objet ne sait pas exprimer. `no-proxy-arp` évite que l'ASA réponde à l'ARP pour ces adresses ; `route-lookup` lui fait choisir l'interface de sortie par la table de routage.

### Tâche 4

Par défaut, `sysopt connection permit-vpn` est actif : le trafic **déchiffré** contourne l'ACL de l'interface `outside`. Conséquence : tout ce que l'agence envoie dans le tunnel est autorisé vers le siège. Pour filtrer, deux solutions :

- garder le comportement par défaut et appliquer un filtre VPN (`group-policy` avec `vpn-filter value <ACL>`, lié au `tunnel-group`) ;
- `no sysopt connection permit-vpn`, et autoriser explicitement les flux de l'agence dans l'ACL de `outside` (avec les adresses réelles).

## Partie 2 : le failover

### Tâche 5 (ASA1)

```
interface GigabitEthernet0/0
 ip address 203.0.113.2 255.255.255.248 standby 203.0.113.3
interface GigabitEthernet0/1
 ip address 10.1.1.254 255.255.255.0 standby 10.1.1.253
failover lan unit primary
failover lan interface FOLINK GigabitEthernet0/3
failover link FOLINK GigabitEthernet0/3
failover interface ip FOLINK 10.255.255.1 255.255.255.252 standby 10.255.255.2
failover key Failover!2026
failover
monitor-interface outside
monitor-interface inside
```

Les adresses de secours servent à surveiller les interfaces (les deux unités s'échangent des messages *hello* sur chaque interface) et à administrer l'unité en attente. Le trafic, lui, utilise toujours l'adresse **active**, portée par l'unité active, avec la même MAC.

### Tâche 6 (ASA2)

```
failover lan unit secondary
failover lan interface FOLINK GigabitEthernet0/3
failover link FOLINK GigabitEthernet0/3
failover interface ip FOLINK 10.255.255.1 255.255.255.252 standby 10.255.255.2
failover key Failover!2026
failover

ASA2#
        Detected an Active mate
Beginning configuration replication from mate.
End configuration replication from mate.
ASA1/sec/stby#
```

ASA2 reçoit **toute** la configuration d'ASA1, y compris le nom d'hôte, le VPN et les clés : il ne garde que les lignes `failover` saisies localement. Toute modification se fait désormais sur l'unité active.

```
ASA1/pri/act# show failover
Failover On
Failover unit Primary
Failover LAN Interface: FOLINK GigabitEthernet0/3 (up)
...
        This host: Primary - Active
                Interface outside (203.0.113.2): Normal (Monitored)
                Interface inside (10.1.1.254): Normal (Monitored)
        Other host: Secondary - Standby Ready
                Interface outside (203.0.113.3): Normal (Monitored)
                Interface inside (10.1.1.253): Normal (Monitored)
Stateful Failover Logical Update Statistics
        Link : FOLINK GigabitEthernet0/3 (up)
        ...
        IKEv2 SA        1          0          ...
        IPsec SA        2          0          ...
```

L'invite `ASA1/pri/act` vient de `prompt hostname priority state` ; elle évite de configurer la mauvaise unité.

### Tâche 7

```
ASA1/pri/act# no failover active

ASA1/pri/stby# show failover | include host
        This host: Primary - Standby Ready
        Other host: Secondary - Active
```

- La session `telnet` reste ouverte : la connexion était répliquée par le lien d'état.
- Un ou deux *pings* perdus au maximum : l'unité secondaire reprend les adresses **et** les MAC actives, et envoie des ARP gratuits.
- Le tunnel n'est pas renégocié : les SA IKEv2 et IPsec sont répliquées (`show crypto ikev2 sa` sur la nouvelle active montre le même tunnel, avec son ancienneté).

Retour : `failover active` sur ASA1.

### Tâche 8

Après l'arrêt d'ASA1, ASA2 ne reçoit plus de *hello* sur le lien de failover : il devient actif après le délai de détection (`failover polltime unit` : 1 s par défaut, 15 s de délai d'attente), quelques secondes en pratique, plus sur un ASAv chargé.

Au redémarrage, ASA1 détecte une unité active et devient **en attente** : le failover actif/en attente n'a pas de préemption, pour éviter une seconde coupure. Pour rendre la main : `failover active` sur ASA1 (ou `no failover active` sur ASA2). La préemption n'existe qu'en actif/actif (`preempt` dans un `failover group`).

## Partie 3 : dépannage

### Ticket A : clé différente

```
ASA1# debug crypto ikev2 protocol 127
ASA1# debug crypto ikev2 platform 127
...
IKEv2-PROTO-2: (10): Failed to verify the proposed policy
IKEv2-PROTO-4: (10): Auth exchange failed
%ASA-4-750003: Local:203.0.113.2:500 Remote:198.51.100.2:500 Username:198.51.100.2 IKEv2 Negotiation aborted due to ERROR: Auth exchange failed

BR# debug crypto ikev2
IKEv2:(SESSION ID = 1,SA ID = 1):Verification of peer's authentication data FAILED
```

L'échange initial (`IKE_SA_INIT`) réussit ; c'est l'échange d'authentification (`IKE_AUTH`) qui échoue. Pense à `undebug all` ensuite.

### Ticket B : ACL de chiffrement non symétrique

- **BR initie** (PC-BR vers PC-IN) : BR propose les sélecteurs `10.9.0.0/24 ↔ 10.1.10.0/24`, plus étroits que ceux de l'ASA. L'ASA, comme répondeur, peut accepter cette proposition restreinte : le tunnel monte, mais seulement pour `10.1.10.0/24`.
- **L'ASA initie** (PC-IN vers PC-BR) : l'ASA propose `10.1.0.0/16 ↔ 10.9.0.0/24` ; BR ne trouve aucune entrée de sa *crypto map* qui couvre ces sélecteurs et refuse (`TS_UNACCEPTABLE`).

Le résultat dépend donc de l'initiateur : c'est un comportement intermittent typique. La règle : des ACL de chiffrement **exactement symétriques**.

### Ticket C : exemption placée après la NAT d'objet

En section 3, l'exemption arrive **après** la PAT de la section 2 : la PAT l'emporte, et on revient au symptôme de la tâche 2. `show nat detail` montre des `translate_hits` sur `LAN-SIEGE` et zéro sur l'exemption. Correction : la replacer en section 1 (`no nat ... after-auto`, puis `nat (inside,outside) 1 source static ...`).

## Réponses aux questions d'entretien

1. Parce que la NAT s'applique avant la sélection de la *crypto map* : sans exemption, le trafic est traduit et ne correspond plus à l'ACL de chiffrement.
2. Il fait contourner l'ACL d'entrée de l'interface par le trafic déchiffré d'un VPN. Pratique, mais tout ce qui arrive par le tunnel est accepté, sauf filtre VPN.
3. *Crypto map* : interopérabilité maximale, VPN par politique. VTI : VPN par routage, protocoles de routage dans le tunnel, configuration plus lisible ; sur ASA depuis la version 9.7.
4. Les connexions (TCP, UDP), les traductions NAT, les SA IKE et IPsec, la table ARP, etc. Les connexions de l'ASA lui-même (SSH vers l'ASA, par exemple) ou certaines inspections ne sont pas toutes répliquées.
5. Pas de préemption en actif/en attente : une bascule de retour causerait une seconde coupure.
6. Actif/en attente : une unité travaille, l'autre attend. Actif/actif : chaque unité est active pour un groupe de contextes (mode multiple obligatoire). *Clustering* : jusqu'à 16 unités qui partagent la charge comme un seul équipement logique.
