# Solution · NetCorp 06 · La sécurisation

Configurations complètes : [`configs/solution/`](configs/solution/) et [la configuration d'ISE](configs/solution/ISE.md). Tous les équipements IOS changent (bloc AAA) ; PAR-WEB est inchangé.

> Sorties abrégées, données à titre indicatif.

## 1. Exemple de plan d'intervention

Le principe : **ne jamais perdre la main** sur un équipement, et **observer avant d'appliquer**.

| Étape | Équipement | Action | Impact | Vérification |
|---|---|---|---|---|
| **Préparation** | | | | |
| 1 | Tous | Sauvegarde et commit Git | Aucun | - |
| 2 | LYO-CORE1, ISE | Port e2/0 en VLAN 30, installation d'ISE, NAD, comptes, politiques | Aucun | `ping ise.netcorp.lab` depuis LYO-RTR1, `show application status ise` |
| **Administration** (un équipement à la fois, console ouverte) | | | | |
| 3 | Un routeur pilote (LYO-RTR1) | `reload in 10`, bloc AAA, `test aaa`, nouvelle session SSH `net.admin` et `net.support`, puis `reload cancel` et sauvegarde | Aucun pour les utilisateurs | R1, R2 |
| 4 | Les 15 autres, puis PAR-FW1 | Même bloc (Ansible), même vérification | Aucun | Live Logs TACACS |
| **Accès au réseau** | | | | |
| 5 | Les 4 switchs d'accès | RADIUS, CoA ; ports en `authentication open` (surveillance), sécurité des ports retirée | Aucun : rien n'est bloqué | Live Logs RADIUS : chaque poste reconnu ? |
| 6 | LYO-SW2, LYO-SW3 | Retrait de `authentication open`, un port à la fois | Réauthentification de chaque poste, quelques secondes | R5 à R7 |
| **Plan de contrôle** | | | | |
| 7 | Les 3 routeurs de bordure | CoPP avec toutes les classes en `exceed-action transmit`, observation des compteurs | Aucun | `show policy-map control-plane` |
| 8 | Les 3 routeurs de bordure | Limites réelles, durcissement des six routeurs | Aucun si les classes sont justes | R10, sessions BGP |
| **Invités** | | | | |
| 9 | LIL-RTR1 | VRF, DHCP, NAT, ACL | Aucun (nouveau service) | R11 |
| **Après** | | | | |
| 10 | Tous | Recette, sauvegarde d'ISE, commit, procédure de secours | - | Procès-verbal |

**Retour arrière** : administration, `no aaa new-model` en console (ou laisser `reload in 10` agir) ; accès au réseau, revenir à `authentication open` (immédiat) ; CoPP, `no service-policy input COPP` sous `control-plane` ; invités, éteindre e0/2.

## A. Administration centralisée

### A2 : le bloc AAA

Identique sur les 16 équipements, à l'interface source près (celle des journaux : Loopback0 ou Vlan99) :

```
aaa new-model
tacacs server ISE
 address ipv4 10.1.30.20
 key Tacacs!NC2026
 timeout 5
aaa group server tacacs+ ISE-TACACS
 server name ISE
 ip tacacs source-interface Loopback0
aaa authentication login default group ISE-TACACS local
aaa authentication login CONSOLE local
aaa authorization exec default group ISE-TACACS local
aaa authorization commands 1 default group ISE-TACACS local
aaa authorization commands 15 default group ISE-TACACS local
aaa authorization config-commands
aaa accounting exec default start-stop group ISE-TACACS
aaa accounting commands 1 default start-stop group ISE-TACACS
aaa accounting commands 15 default start-stop group ISE-TACACS
line con 0
 login authentication CONSOLE
line vty 0 4
 no login local
```

- `group ISE-TACACS local` : la méthode `local` n'est essayée que si ISE **ne répond pas**. Un refus d'ISE est définitif : on ne contourne pas un mot de passe faux avec le compte local.
- La console reste en local : c'est le dernier recours, et une console n'autorise pas les commandes par défaut (`aaa authorization console` absent).
- La source doit être celle déclarée dans ISE, sinon la requête est ignorée (*Unknown NAD* dans les journaux d'ISE).

```
LYO-RTR1# test aaa group ISE-TACACS net.admin NetAdmin!2026 new-code
User successfully authenticated

USER ATTRIBUTES

username             0   "net.admin"
priv-lvl             0   15
```

### A3 : les droits

```
PAR-DIST1> show ip ospf neighbor
Neighbor ID     Pri   State           Dead Time   Address         Interface
10.2.255.2        0   FULL/  -        00:00:35    10.2.250.13     Ethernet0/0
...
PAR-DIST1> telnet 10.2.255.1
Command authorization failed.
```

Le *shell profile* fixe le niveau de départ (1 pour le support) ; le *command set* filtre chaque commande, **quel que soit le niveau** : même si le support connaît le secret `enable`, `configure terminal` lui sera refusé par ISE. Le secret `enable` reste néanmoins partagé : à consigner dans les réserves.

### A4 : PAR-FW1

```
aaa-server ISE-TACACS protocol tacacs+
aaa-server ISE-TACACS (outside) host 10.1.30.20
 key Tacacs!NC2026
aaa authentication ssh console ISE-TACACS LOCAL
aaa authentication enable console ISE-TACACS LOCAL
aaa authorization exec authentication-server auto-enable
aaa authorization command ISE-TACACS LOCAL
aaa accounting ssh console ISE-TACACS
aaa accounting command ISE-TACACS
```

`auto-enable` place directement un administrateur au niveau 15 que lui donne ISE, sans second mot de passe.

## B. Contrôle d'accès au réseau

### B1 : RADIUS

```
radius server ISE
 address ipv4 10.1.30.20 auth-port 1812 acct-port 1813
 key Radius!NC2026
 timeout 3
 retransmit 2
aaa group server radius ISE-RADIUS
 server name ISE
 ip radius source-interface Vlan99
aaa authentication dot1x default group ISE-RADIUS
aaa authorization network default group ISE-RADIUS
aaa accounting dot1x default start-stop group ISE-RADIUS
aaa server radius dynamic-author
 client 10.1.30.20 server-key Radius!NC2026
dot1x system-auth-control
radius-server dead-criteria time 10 tries 3
radius-server deadtime 5
```

`dead-criteria` : sans réponse pendant 10 s et après 3 essais, ISE est déclaré mort ; `deadtime 5` : le switch ne le réessaie qu'au bout de 5 minutes.

### B2 : Lyon en mode fermé

```
interface Ethernet1/1
 description LYO-PC3 (portable, 802.1X)
 switchport access vlan 20
 switchport mode access
 authentication event server dead action authorize vlan 20
 authentication event server alive action reinitialize
 authentication order dot1x mab
 authentication priority dot1x mab
 authentication port-control auto
 authentication periodic
 authentication timer reauthenticate server
 mab
 dot1x pae authenticator
 dot1x timeout tx-period 10
 spanning-tree portfast
 spanning-tree bpduguard enable
```

- `order dot1x mab` : on attend un supplicant, puis on bascule en MAB (après environ 30 s : trois envois EAPOL espacés de 10 s). `priority dot1x mab` : un supplicant qui se manifeste plus tard reprend la main sur MAB.
- La **sécurité des ports** est retirée : c'est désormais l'authentification qui décide qui se connecte, et les deux mécanismes se gênent quand le VLAN change.
- `server dead action authorize vlan 20` : quand ISE tombe, un **nouveau** poste n'est pas bloqué, il arrive dans le VLAN des utilisateurs (*critical VLAN*) ; `alive action reinitialize` le réauthentifie quand ISE revient.

```
LYO-SW3# show authentication sessions interface Ethernet1/1 details
            Interface:  Ethernet1/1
          MAC Address:  5254.00xx.xxxx
            User-Name:  claire
               Status:  Authorized
               Domain:  DATA
       Oper host mode:  single-host
     Session timeout:  N/A
      Vlan Group:  Vlan: 20
Method status list:
       Method           State
        dot1x           Authc Success
```

### B3 : la politique d'ISE

Voir [ISE.md](configs/solution/ISE.md), section 6. L'ordre des règles est essentiel : la règle de Paris d'abord, puis les règles 802.1X et MAB, puis la règle par défaut qui envoie tout inconnu dans le VLAN 666, un VLAN **sans passerelle**.

### B4 : Paris en surveillance

```
interface Ethernet1/0
 authentication open
 authentication order dot1x mab
 authentication priority dot1x mab
 authentication port-control auto
 mab
 dot1x pae authenticator
```

`authentication open` laisse passer le trafic quel que soit le résultat. ISE renvoie `PermitAccess`, sans VLAN : on obtient, sans rien casser, la liste de ce qui se brancherait, et ce qui serait refusé en mode fermé.

## C. Plan de contrôle et durcissement

### C1 : CoPP

```
policy-map COPP
 class COPP-ROUTAGE
  police cir 1000000 conform-action transmit exceed-action transmit
 class COPP-GESTION
  police cir 256000 conform-action transmit exceed-action drop
 class COPP-ICMP
  police cir 64000 conform-action transmit exceed-action drop
 class class-default
  police cir 128000 conform-action transmit exceed-action drop
control-plane
 service-policy input COPP

PAR-RTR1# show policy-map control-plane
 Control Plane
  Service-policy input: COPP
    Class-map: COPP-ROUTAGE (match-all)
      ...
    Class-map: COPP-ICMP (match-all)
      2031 packets, 2900268 bytes
      ...
        conformed 412 packets, ...; actions: transmit
        exceeded 1619 packets, ...; actions: drop
```

- La classe de routage ne détruit rien (`exceed-action transmit`) : la police ne sert qu'à **mesurer**. Un plan de contrôle qui jette des paquets BGP ou BFD sous charge fait tomber les sessions qu'il devait protéger.
- `COPP-GESTION` doit contenir les **réponses** de ce que le routeur initie : TACACS+ (port source 49), DNS (port source 53). Oublier TACACS+ ici, c'est des connexions SSH qui échouent par intermittence.
- LYO-RTR1 et PAR-RTR1 sont serveurs DHCP (requêtes relayées, port 67) et NTP : d'où ces deux lignes.

### C2 : durcissement

```
login block-for 120 attempts 5 within 60
login on-failure log
login on-success log
ip ssh time-out 60
ip ssh authentication-retries 3
```

Pendant les 120 s de blocage, plus aucune connexion n'est acceptée, sauf depuis les adresses d'un éventuel `login quiet-mode access-class` : une amélioration possible, avec `MGMT-ACCESS`.

## D. Réseau invité de Lille

```
vrf definition INVITES
 address-family ipv4
ip dhcp excluded-address vrf INVITES 10.12.50.200 10.12.50.254
ip dhcp pool LIL-INVITES
 vrf INVITES
 network 10.12.50.0 255.255.255.0
 default-router 10.12.50.254
 dns-server 198.51.100.53
 lease 0 4
interface Ethernet0/2
 vrf forwarding INVITES
 ip address 10.12.50.254 255.255.255.0
 ip access-group INVITES-ENTRANT in
 ip nat inside
ip route vrf INVITES 0.0.0.0 0.0.0.0 Ethernet0/0 100.64.12.1
ip nat inside source list NAT-INVITES interface Ethernet0/0 vrf INVITES overload
```

- La VRF ne contient que le réseau invité et une route par défaut vers ISP2, désignée par l'interface **globale** `Ethernet0/0` : aucune route vers NetCorp, ni le DMVPN.
- Le mot-clé `vrf INVITES` de la NAT crée des traductions rattachées à la VRF : les réponses reviennent dans la bonne table.
- L'ACL `INVITES-ENTRANT` ajoute une seconde barrière : même par Internet, aucune destination privée, et rien vers le routeur hormis le DHCP. Les VTY ne sont pas joignables depuis une VRF sans `vrf-also` sur `access-class`.

```
LIL-RTR1# show ip nat translations vrf INVITES
Pro  Inside global         Inside local          Outside local         Outside global
icmp 100.64.12.2:1         10.12.50.10:1         198.51.100.1:1        198.51.100.1:1
```

## Points d'attention pour la suite

- ISE est **unique** : sa perte prive les administrateurs de leurs comptes nominatifs (secours local) et met Lyon en VLAN *critical*.
- Le compte `admin` et le secret `enable` sont encore **communs** à tous les équipements.
- Paris est en mode surveillance : à fermer après analyse des journaux.
- NetCorp 07 : NetCorp rachète une société, avec son propre réseau sous EIGRP et des adresses en conflit.
