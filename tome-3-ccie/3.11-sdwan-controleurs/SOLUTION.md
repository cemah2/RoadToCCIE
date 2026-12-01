# Solution · Lab 3.11 · SD-WAN Cisco : contrôleurs, autorité de certification et plan de contrôle

> Sorties abrégées, données à titre indicatif : elles varient selon les versions.

## Partie 1 : l'architecture

### Tâche 1

| Contrôleur | Rôle | Protocole | S'il tombe |
|---|---|---|---|
| **Manager** (vManage) | Interface web, API, modèles et politiques, statistiques ; pousse la configuration par NETCONF | NETCONF sur DTLS ou TLS, HTTPS | Plus de modification ni de supervision ; le réseau **continue de fonctionner** |
| **Validator** (vBond) | Premier point de contact : authentifie chaque élément, lui indique où sont le Manager et les Controllers, aide à traverser la NAT | DTLS (UDP 12346), sessions temporaires | Plus aucun **nouvel** élément ne rejoint le réseau ; l'existant continue |
| **Controller** (vSmart) | Plan de contrôle : reçoit et redistribue les routes (OMP), les TLOC, les clés, applique les politiques centralisées | OMP sur DTLS ou TLS | Les routeurs gardent leurs routes pendant le *graceful restart* d'OMP (12 h par défaut), puis les perdent : on en déploie toujours deux |

- **VPN 0** : le transport (les interfaces WAN), seul VPN où passent les tunnels et les connexions de contrôle.
- **VPN 512** : la gestion hors bande, jamais transportée dans la fabric.
- **VPN 1 à 511** : les VPN de service, c'est-à-dire les réseaux des utilisateurs (des VRF, transportées entre sites).

## Partie 2 : l'amorçage

### Tâche 2

```
VBOND# config
VBOND(config)# system
VBOND(config-system)#  host-name VBOND
VBOND(config-system)#  system-ip 10.255.0.2
VBOND(config-system)#  site-id 1000
VBOND(config-system)#  organization-name NETCORP-SDWAN
VBOND(config-system)#  vbond 172.16.0.2 local vbond-only
VBOND(config-system)# vpn 0
VBOND(config-vpn-0)#  interface ge0/0
VBOND(config-interface-ge0/0)#   ip address 172.16.0.2/24
VBOND(config-interface-ge0/0)#   tunnel-interface
VBOND(config-tunnel-interface)#    encapsulation ipsec
...
VBOND(config)# commit and-quit
Commit complete.
```

Configurations complètes : [VMANAGE](configs/solution/VMANAGE.cfg), [VBOND](configs/solution/VBOND.cfg), [VSMART](configs/solution/VSMART.cfg).

- Le Validator est une image de routeur SD-WAN (vEdge) que `local vbond-only` cantonne au rôle de Validator : c'est pourquoi ses interfaces s'appellent `eth0` (gestion) et `ge0/0`.
- `tunnel-interface` désigne l'interface par laquelle passent les connexions de contrôle.
- Le `system-ip` n'est pas une adresse routée : c'est un **identifiant** (comme un *router-id*), unique dans la fabric.

### Tâche 3

```
VSMART# show control connections
(vide)
VSMART# show control connections-history
PEER    PEER    PEER      SITE  ...  LOCAL      REMOTE
TYPE    PROTOCOL SYSTEM IP ID   ...  ERROR      ERROR
vbond   dtls    0.0.0.0   0     ...  NOCERTFIN  ...
```

Pas de certificat signé, pas de racine de confiance : la session DTLS vers le Validator ne peut pas s'authentifier.

## Partie 3 : la PKI

### Tâche 4

```
VMANAGE# vshell
vmanage:~$ cat > creer-ca.sh      (coller le script, puis Ctrl-D)
vmanage:~$ bash creer-ca.sh
subject=C = FR, ST = Rhone, L = Lyon, O = NETCORP-SDWAN, CN = ca.netcorp.lab
notAfter=...
-----BEGIN CERTIFICATE-----
MIID...
-----END CERTIFICATE-----
```

**Administration > Settings** :

| Paramètre | Valeur |
|---|---|
| *Organization Name* | `NETCORP-SDWAN` (deux saisies identiques) |
| *Validator* | `172.16.0.2`, port 12346 |
| *Controller Certificate Authorization* | *Enterprise Root Certificate*, contenu de `ROOTCA.pem` collé |

La clé privée de l'autorité (`ROOTCA.key`) reste sur VMANAGE pour le lab ; en production, elle ne quitte jamais un serveur dédié, souvent hors ligne.

### Tâche 5

```
VBOND# request execute vpn 512 scp admin@192.168.255.1:/home/admin/ROOTCA.pem /home/admin/
VBOND# request root-cert-chain install /home/admin/ROOTCA.pem
Uploading root-ca-cert-chain via VPN 0
Successfully installed the root certificate chain
```

Même chose sur VSMART, et sur VMANAGE (`request root-cert-chain install /home/admin/ROOTCA.pem`).

### Tâche 6

Pour chaque contrôleur, l'interface web génère une paire de clés et une CSR dont le sujet contient l'organisation. On récupère le texte de la CSR (*View CSR*), on le colle dans un fichier sur VMANAGE, puis :

```
vmanage:~$ cat > vbond.csr        (coller, Ctrl-D)
vmanage:~$ bash signer.sh vbond.csr
subject=C = US, ..., O = NETCORP-SDWAN, CN = vbond-...
issuer=C = FR, ..., CN = ca.netcorp.lab
-----BEGIN CERTIFICATE-----
...
```

Le certificat collé dans **Install Certificate** est rattaché à la bonne machine par sa clé publique. SD-WAN Manager pousse ensuite à chaque contrôleur la liste des contrôleurs autorisés (numéros de série des certificats) : c'est elle que le Validator consulte pour accepter ou refuser un pair.

## Partie 4 : vérifications et dépannage

### Tâche 7

```
VSMART# show control connections
                                                                                       PEER                                          PEER
PEER    PEER     PEER            SITE       DOMAIN PEER                                PRIV  PEER                                    PUB
TYPE    PROTOCOL SYSTEM IP       ID         ID     PRIVATE IP                          PORT  PUBLIC IP                               PORT  REMOTE COLOR  STATE UPTIME
---------------------------------------------------------------------------------------------------------------------------------------------------------
vbond   dtls     0.0.0.0         0          0      172.16.0.2                          12346 172.16.0.2                              12346 default       up    0:00:12:31
vmanage dtls     10.255.0.1      1000       0      172.16.0.1                          12846 172.16.0.1                              12846 default       up    0:00:12:29

VBOND# show orchestrator connections
PEER     PEER     PEER         SITE  PEER          ...  STATE
TYPE     PROTOCOL SYSTEM IP    ID    PRIVATE IP    ...
vsmart   dtls     10.255.0.3   1000  172.16.0.3    ...  up
vmanage  dtls     10.255.0.1   1000  172.16.0.1    ...  up
```

- Le Controller garde une connexion **permanente** vers le Validator (pour être annoncé aux futurs routeurs) et vers le Manager.
- Les connexions passent en **DTLS** (UDP) ; TLS est possible entre Controller et Manager.
- Les ports au-delà de 12346 viennent du nombre de cœurs du Manager : chaque cœur a sa propre instance, sur un port différent.

### Ticket A : organisation différente

```
VSMART# show control connections-history
PEER    PEER                       LOCAL      REMOTE
TYPE    PROTOCOL  ...              ERROR      ERROR
vbond   dtls      ...              CRTVERFL   -
```

Le nom d'organisation fait partie du **sujet** du certificat et de la vérification : un seul caractère différent, et le contrôle d'identité échoue (`CRTVERFL` : *certificate verification failed*, ou un code voisin selon les versions). Correction : remettre `NETCORP-SDWAN`, puis régénérer la CSR et le certificat si le changement a été fait avant la signature.

### Ticket B : horloge décalée

Les certificats ont une période de validité (*notBefore*, *notAfter*) : à une date hors de cette période, chaque contrôleur rejette les certificats de l'autre (erreur de vérification). Les connexions tombent dès leur renégociation. C'est pourquoi tous les éléments d'un SD-WAN suivent une source NTP commune, de préférence avant de générer le moindre certificat.

## Réponses aux questions d'entretien

1. Manager : administration, modèles, politiques, supervision. Validator : authentification et orchestration initiale, traversée de NAT. Controller : plan de contrôle OMP et politiques centralisées.
2. Parce que c'est la seule adresse que tout routeur connaît au démarrage : il faut qu'il la joigne depuis n'importe quel transport, Internet compris.
3. VPN 0 : transport et contrôle. VPN 512 : gestion hors bande.
4. Par un certificat signé par une autorité de confiance commune ; l'organisation (sujet du certificat) et la racine doivent être identiques partout, et le numéro de série figurer dans la liste autorisée.
5. `show control connections-history` (codes d'erreur local et distant), `show control local-properties`, horloge, organisation, joignabilité UDP du Validator, liste des numéros de série.
6. Parce que la vérification d'un certificat compare sa période de validité à l'heure locale.
