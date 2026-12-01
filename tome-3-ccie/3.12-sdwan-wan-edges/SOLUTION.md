# Solution · Lab 3.12 · SD-WAN Cisco : raccordement des WAN Edges (Catalyst 8000V)

> Sorties abrégées, données à titre indicatif : elles varient selon les versions.

## Partie 1 : autoriser les routeurs

### Tâche 1

Le fichier de provisionnement (`serialFile.viptela`) est **signé par Cisco** : il contient, pour chaque appareil virtuel, un numéro de châssis (UUID) et un jeton d'activation à usage unique. SD-WAN Manager le transmet au Validator et aux Controllers, qui refuseront tout routeur absent de la liste.

```
VBOND# show orchestrator valid-vedges
CHASSIS NUMBER                              SERIAL NUMBER    VALIDITY   ORG
C8K-5F0A9E8B-0C3D-4E21-9A6B-1F2E3D4C5B6A    ...              valid      NETCORP-SDWAN
C8K-...                                                      valid      NETCORP-SDWAN
C8K-...                                                      valid      NETCORP-SDWAN
```

### Tâche 2

En mode automatique, c'est le **Validator** qui signe le certificat d'un routeur virtuel, une fois le jeton vérifié. Les contrôleurs, eux, restent signés par l'autorité de NetCorp (lab 3.11) : le routeur doit donc avoir la racine de NetCorp pour leur faire confiance.

## Partie 2 : amorcer les routeurs

### Tâche 3

```
Router# controller-mode enable
Enabling controller mode will erase the nvram filesystem, remove all configuration files, and reload the box!
Ensure the BOOT variable points to a valid image
Continue? [confirm]
...
Router# config-transaction
Router(config)# hostname EDGE-PAR
Router(config)# system
Router(config-system)#  system-ip 10.255.1.2
...
Router(config)# commit
```

Configuration complète : [EDGE-PAR](configs/solution/EDGE-PAR.cfg).

- `config-transaction` remplace `configure terminal` en mode contrôleur : rien n'est appliqué avant `commit`.
- L'interface `Tunnel1` (en `tunnel mode sdwan`) n'est pas un tunnel vers un pair : elle porte le TLOC de Gi1, c'est-à-dire l'extrémité locale de tous les tunnels de ce transport.
- Couleurs : `biz-internet` est une couleur **publique** (les routeurs tentent d'utiliser l'adresse après NAT) ; `mpls` est **privée** (adresse de l'interface). `restrict` limite les tunnels aux TLOC de **même** couleur.

### Tâche 4

```
EDGE-PAR# copy scp://admin@172.16.0.1/ROOTCA.pem bootflash:
EDGE-PAR# request platform software sdwan root-cert-chain install bootflash:ROOTCA.pem
Uploading root-ca-cert-chain via VPN 0
Copying ... /bootflash/ROOTCA.pem via VPN 0
Successfully installed the root certificate chain
EDGE-PAR# request platform software sdwan vedge_cloud activate chassis-number C8K-5F0A9E8B-0C3D-4E21-9A6B-1F2E3D4C5B6A token 0a1b2c3d4e5f60718293a4b5c6d7e8f9
```

Le routeur présente au Validator son numéro de châssis et son jeton ; s'ils figurent dans la liste, le Validator signe son certificat et lui indique le Manager et le Controller. Le jeton n'est utilisable **qu'une fois** : un C8000V réinstallé demande un nouvel appareil dans le portail, ou une remise à zéro dans SD-WAN Manager.

### Tâche 5

```
EDGE-PAR# show sdwan control connections
PEER    PEER  PEER          SITE  DOMAIN PEER          PRIV  PEER          PUB                           LOCAL         REMOTE
TYPE    PROT  SYSTEM IP     ID    ID     PRIVATE IP    PORT  PUBLIC IP     PORT  ORGANIZATION            COLOR         COLOR      STATE  UPTIME
vsmart  dtls  10.255.0.3    1000  1      172.16.0.3    12346 172.16.0.3    12346 NETCORP-SDWAN           biz-internet  default    up     0:00:05:12
vsmart  dtls  10.255.0.3    1000  1      172.16.0.3    12346 172.16.0.3    12346 NETCORP-SDWAN           mpls          default    up     0:00:05:10
vmanage dtls  10.255.0.1    1000  0      172.16.0.1    12746 172.16.0.1    12746 NETCORP-SDWAN           biz-internet  default    up     0:00:05:11
```

- Une connexion au **Controller par transport** (redondance du plan de contrôle) ; une seule au **Manager** ; la connexion au Validator n'est que temporaire (elle disparaît une fois l'amorçage fait).
- `show sdwan control local-properties` montre l'organisation, le certificat (valide, signé par le Validator), le numéro de châssis et chaque TLOC avec son adresse privée et publique.

## Partie 3 : le plan de données

### Tâche 6

```
EDGE-PAR# show sdwan omp tlocs
tloc entries for 10.255.1.1  mpls ipsec          C,I,R
tloc entries for 10.255.1.1  biz-internet ipsec  C,I,R
tloc entries for 10.255.1.2  mpls ipsec          C,Red,R
tloc entries for 10.255.1.2  biz-internet ipsec  C,Red,R
tloc entries for 10.255.1.11 biz-internet ipsec  C,I,R

EDGE-PAR# show sdwan bfd sessions
SYSTEM IP     SITE ID  STATE  SOURCE TLOC COLOR  REMOTE TLOC COLOR  SOURCE IP    DST PUBLIC IP  ...  TRANSITIONS
10.255.1.1    1        up     biz-internet       biz-internet       100.64.2.2   100.64.1.2          0
10.255.1.1    1        up     mpls               mpls               10.200.2.2   10.200.1.2          0
10.255.1.11   11       up     biz-internet       biz-internet       100.64.2.2   100.64.11.2         0
```

- Un **TLOC** = `system-ip` + couleur + encapsulation. Le Controller reçoit les TLOC de chaque routeur et les redistribue à tous.
- BFD tourne dans chaque tunnel IPsec entre deux TLOC compatibles : il mesure la disponibilité, la latence, les pertes et la gigue (utilisées par le routage applicatif, lab 3.13).
- Paris : 2 sessions vers Lyon (une par couleur commune), 1 vers Bordeaux (seule couleur commune). Bordeaux : 1 vers Lyon, 1 vers Paris.

### Tâche 7

Sans `restrict`, EDGE-LYO tente aussi des tunnels `mpls` ↔ `biz-internet` (vers `100.64.2.2` depuis `10.200.1.2`, par exemple). Les deux transports ne se joignent pas : ces sessions restent **down** (`show sdwan bfd sessions`), elles encombrent les tables et les tableaux de bord. `restrict` les supprime. On l'emploie sur les couleurs privées qui ne voient pas Internet.

## Partie 4 : le VPN de service

### Tâche 8

```
vrf definition 10
 rd 1:10
 address-family ipv4
 exit-address-family
interface GigabitEthernet3
 vrf forwarding 10
 ip address 10.111.10.1 255.255.255.0
sdwan
 omp
  address-family ipv4 vrf 10
   advertise connected

EDGE-BDX# show sdwan omp routes vrf 10
VPN  PREFIX           FROM PEER    ID  LABEL  STATUS  ATTRIBUTE TYPE  TLOC IP      COLOR         ENCAP
10   10.101.10.0/24   10.255.0.3   1   1003   C,I,R   installed       10.255.1.1   biz-internet  ipsec
10   10.101.10.0/24   10.255.0.3   2   1003   R       installed       10.255.1.1   mpls          ipsec
10   10.102.10.0/24   10.255.0.3   3   1003   C,I,R   installed       10.255.1.2   biz-internet  ipsec
...
```

Chaque préfixe est annoncé avec **tous** les TLOC de son site ; EDGE-BDX ne peut utiliser que ceux qu'il joint par BFD (`biz-internet`). Le *label* identifie le VPN de service dans l'en-tête du tunnel (comme un label MPLS).

### Tâche 9

Un routeur en mode *CLI* se configure localement ; une fois un modèle attaché, il passe en mode **géré** (*vManage mode*) : SD-WAN Manager devient la seule source de sa configuration, toute modification locale est écrasée au prochain envoi. C'est la condition pour les politiques et les groupes de configuration des labs suivants, et pour un parc homogène.

## Réponses aux questions d'entretien

1. Pour qu'un routeur volé, cloné ou inconnu ne puisse pas rejoindre le réseau : l'identité (châssis, certificat) est vérifiée par le Validator contre une liste signée.
2. L'extrémité d'un transport : `system-ip`, couleur et encapsulation ; il porte les adresses privée et publique de l'interface.
3. Une couleur nomme un transport et indique s'il est public ou privé ; `restrict` interdit les tunnels vers les TLOC d'autres couleurs.
4. Pour deux couleurs restreintes : 2 × N × (N − 1) / 2 sessions, soit N × (N − 1).
5. Les routes des VPN de service, les TLOC, les routes de services (pare-feu…), les clés de chiffrement et les politiques.
6. CLI : souple, mais chaque routeur dérive. Géré : configuration centralisée et homogène, mais toute modification passe par SD-WAN Manager.
