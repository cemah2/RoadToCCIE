# Solution · Lab 2.32 · Contrôle d'accès au réseau : 802.1X, MAB et VLAN dynamiques avec ISE

> Sorties abrégées, données à titre indicatif. Les adresses MAC dépendent de ton lab.

## Partie 1 : le switch

### Tâche 1

```
aaa authentication dot1x default group ISE-RAD
aaa authorization network default group ISE-RAD
aaa accounting dot1x default start-stop group ISE-RAD
!
aaa server radius dynamic-author
 client 10.0.99.30 server-key Radius!2026
!
dot1x system-auth-control
!
radius-server attribute 6 on-for-login-auth
radius-server attribute 8 include-in-access-req
radius-server attribute 25 access-request include
radius-server vsa send accounting
radius-server vsa send authentication
```

- `aaa authorization network` est indispensable pour que le switch **applique** ce qu'ISE renvoie (VLAN, ACL).
- `aaa server radius dynamic-author` fait du switch un serveur CoA : il accepte les ordres d'ISE.
- L'attribut 8 (*Framed-IP-Address*) donne à ISE l'adresse IP du poste ; les VSA Cisco transportent l'identifiant de session commun (`audit-session-id`) qui relie l'authentification, l'*accounting* et le CoA.

### Tâche 2

```
interface range Ethernet1/0 - 2
 switchport mode access
 switchport access vlan 66
 authentication order dot1x mab
 authentication priority dot1x mab
 authentication port-control auto
 authentication periodic
 authentication timer reauthenticate server
 mab
 dot1x pae authenticator
 dot1x timeout tx-period 10
 spanning-tree portfast edge
```

| Commande | Rôle |
|---|---|
| `switchport access vlan 66` | VLAN utilisé si ISE autorise sans préciser de VLAN : la quarantaine, par prudence |
| `authentication order dot1x mab` | Essayer 802.1X d'abord, puis MAB |
| `authentication priority dot1x mab` | Si un poste commence à parler 802.1X après un MAB réussi, 802.1X reprend la main |
| `authentication port-control auto` | Le port ne laisse passer que l'EAPOL (et de quoi faire MAB) tant que la session n'est pas autorisée |
| `authentication periodic` et `timer reauthenticate server` | Réauthentifier au rythme demandé par ISE (attribut *Session-Timeout*) |
| `dot1x timeout tx-period 10` | Une requête EAPOL toutes les 10 s au lieu de 30 : MAB démarre plus vite |

Tant qu'ISE n'a pas de politique, les sessions échouent ou sont refusées (*policy set* `Default`) : les ports restent fermés.

## Partie 2 : la politique dans ISE

### Tâche 3

- *Administration > Identity Management > Groups > User Identity Groups* : `EMPLOYES` ; *Identities > Users* : `claire`, membre d'`EMPLOYES`.
- *Endpoint Identity Groups* : `IMPRIMANTES`.
- *Context Visibility > Endpoints > +* : adresse MAC de PRN1 (par exemple `00:50:79:66:68:06`), *Static Group Assignment* coché, groupe `IMPRIMANTES`.

### Tâche 4

| Profil | Type d'accès | Tâche courante | Attributs RADIUS renvoyés |
|---|---|---|---|
| `AP-VLAN10-EMPLOYES` | `ACCESS_ACCEPT` | *VLAN* : 10 | `Tunnel-Type = VLAN (13)`, `Tunnel-Medium-Type = 802 (6)`, `Tunnel-Private-Group-ID = 10` |
| `AP-VLAN20-IMPRIMANTES` | `ACCESS_ACCEPT` | *VLAN* : 20 | Idem avec `20` |
| `AP-VLAN66-QUARANTAINE` | `ACCESS_ACCEPT` | *VLAN* : 66 | Idem avec `66` |

Le résumé des attributs (*Attributes Details*) en bas de chaque profil montre exactement ce qui partira dans l'`Access-Accept`.

### Tâche 5

*Policy > Policy Sets > +*, placé **au-dessus** de `Default` :

- Nom `NetCorp-Acces-Lyon` ; condition `DEVICE·Location EQUALS All Locations#Lyon` ; protocoles `Default Network Access` (PEAP et la recherche d'hôte pour MAB y sont autorisés).

*Authentication Policy* :

| Règle | Condition | Source d'identités | Options |
|---|---|---|---|
| `Dot1X` | `Wired_802.1X` | `Internal Users` | Par défaut (refus si inconnu) |
| `MAB` | `Wired_MAB` | `Internal Endpoints` | *If User not found* : `CONTINUE` |
| `Default` | – | `DenyAccess` | |

*Authorization Policy* :

| Règle | Condition | Profil |
|---|---|---|
| `Employes` | `Wired_802.1X` ET `InternalUser·IdentityGroup EQUALS User Identity Groups:EMPLOYES` | `AP-VLAN10-EMPLOYES` |
| `Imprimantes` | `IdentityGroup·Name EQUALS Endpoint Identity Groups:IMPRIMANTES` | `AP-VLAN20-IMPRIMANTES` |
| `Inconnus` | `Wired_MAB` | `AP-VLAN66-QUARANTAINE` |
| `Default` | – | `DenyAccess` |

`CONTINUE` est la clé du MAB : une adresse MAC inconnue n'est pas une erreur d'authentification, on laisse l'autorisation décider (ici : la quarantaine). Remarque : le `test aaa` du lab 2.31 (PAP) tombe maintenant dans ce *policy set* et est refusé par la règle `Default` : c'est normal.

## Partie 3 : les tests

### Tâche 6

```
lnx2$ bash connexion-8021x.sh
Connection successfully activated
ens3   UP   10.1.10.11/24

SW1# show authentication sessions interface Ethernet1/0 details
            Interface:  Ethernet1/0
          MAC Address:  5000.0005.0000
         IPv4 Address:  10.1.10.11
            User-Name:  claire
               Status:  Authorized
               Domain:  DATA
       Oper host mode:  single-host
     Oper control dir:  both
    Common Session ID:  0A00630B00000012001A2B3C
Server Policies:
           Vlan Group:  Vlan: 10
Method status list:
       Method           State
        dot1x           Authc Success
          mab           Stopped
```

Dans les *Live Logs* : `claire`, *policy set* `NetCorp-Acces-Lyon`, règles `Dot1X` et `Employes`, profil `AP-VLAN10-EMPLOYES`. Le détail montre la négociation PEAP (tunnel TLS) puis MSCHAPv2 à l'intérieur.

### Tâche 7

```
PRN1> ip dhcp
DDORA IP 10.1.20.11/24 GW 10.1.20.254

PC3> ip dhcp
DDORA IP 10.1.66.11/24 GW 10.1.66.254

SW1# show authentication sessions
Interface    MAC Address    Method  Domain  Status Fg  Session ID
Et1/0        5000.0005.0000 dot1x   DATA    Auth       0A00630B00000012001A2B3C
Et1/1        0050.7966.6806 mab     DATA    Auth       0A00630B00000013001A2C41
Et1/2        0050.7966.6807 mab     DATA    Auth       0A00630B00000014001A2D50
```

Il faut environ 30 secondes : le switch envoie d'abord des requêtes EAPOL (3 essais espacés de 10 s), sans réponse, avant de passer à MAB. La première requête DHCP de VPCS est perdue pendant ce temps : il faut la relancer. En production, on raccourcit ce délai (`tx-period`, `max-reauth-req`) ou on inverse l'ordre pour certains ports (`authentication order mab dot1x`).

### Tâche 8

Dans les *Live Logs*, une ligne rouge pour `claire`. Le détail donne le **motif d'échec** (l'authentification de l'utilisateur interne a échoué : mauvais mot de passe ; le libellé et le numéro exacts dépendent de la version) et les **étapes** (*Steps*) : on y voit le tunnel PEAP s'établir, puis l'échec de MSCHAPv2 à l'intérieur. C'est la démarche à retenir : ouvrir la ligne, lire le motif, puis l'étape où la négociation s'arrête.

```
SW1# show authentication sessions interface Ethernet1/0 details | include Status|dot1x|mab
               Status:  Unauthorized
        dot1x           Authc Failed
```

Selon la configuration, après l'échec de 802.1X, le switch peut essayer MAB : LNX2 se retrouve alors dans la quarantaine (règle `Inconnus`), ce qui est un comportement souhaitable pour un poste mal configuré.

### Tâche 9

Ajouter PC3 au groupe `IMPRIMANTES` ne change **rien** sur SW1 : la session existe déjà, avec son VLAN. ISE ne sait pas, de lui-même, qu'il doit prévenir le switch (sauf si le profilage est réglé pour envoyer un CoA).

*Operations > RADIUS > Live Sessions* : sur la ligne de PC3, *CoA > Session reauthentication*.

```
SW1# show authentication sessions interface Ethernet1/2 details | include Vlan|mab
           Vlan Group:  Vlan: 20
          mab           Authc Success
PC3> ip dhcp
DDORA IP 10.1.20.12/24 GW 10.1.20.254
```

### Tâche 10

Sans CoA, une décision d'ISE ne s'applique qu'à la prochaine authentification : un poste compromis resterait connecté, un changement de groupe ne prendrait effet qu'au prochain branchement. Le CoA (RFC 5176) permet de réauthentifier, de déconnecter (*port bounce*, *port shutdown*) ou de changer les droits d'une session en cours. ISE envoie la requête vers le switch, en UDP **1700** (port Cisco par défaut ; 3799 selon la RFC).

### Tâche 11

| Mode | Fonctionnement | Intérêt |
|---|---|---|
| Surveillance (*monitor*) | `authentication open` : le port laisse tout passer, les authentifications sont faites et journalisées sans conséquence | Découvrir ce qui échouerait, sans couper personne |
| Impact limité (*low impact*) | Port ouvert, mais une ACL de port ne laisse passer que l'essentiel (DHCP, DNS, PXE) avant l'authentification ; ISE envoie une dACL après | Protéger sans casser les démarrages réseau et les équipements lents |
| Fermé (*closed*) | Rien ne passe avant l'authentification, sauf l'EAPOL | La sécurité maximale |

Passer directement en mode fermé, c'est découvrir le premier jour toutes les imprimantes, badgeuses et caméras oubliées… quand elles cessent de fonctionner.

`multi-auth` autorise plusieurs équipements par port, chacun avec sa session (un switch de bureau, un hub). `multi-domain` autorise **un** équipement dans le domaine données et **un** téléphone dans le domaine voix (VLAN voix, attribut `device-traffic-class=voice`).

## Réponses aux questions d'entretien

1. Le **supplicant** (le poste), l'**authentificateur** (le switch) et le **serveur d'authentification** (ISE). EAPOL entre le poste et le switch, RADIUS (EAP encapsulé) entre le switch et ISE.
2. PEAP construit un tunnel TLS avec le certificat du **serveur** seul, puis authentifie l'utilisateur par mot de passe (MSCHAPv2) à l'intérieur. EAP-TLS authentifie les **deux** côtés par certificat : plus sûr, mais il faut une infrastructure de certificats.
3. L'authentification par l'adresse MAC, pour les équipements sans supplicant. Une adresse MAC se lit et se recopie facilement : on limite donc fortement les droits (VLAN dédié, dACL) et on complète par le profilage.
4. En renvoyant dans l'`Access-Accept` les attributs de tunnel (`Tunnel-Type`, `Tunnel-Medium-Type`, `Tunnel-Private-Group-ID`), que le switch applique au port grâce à `aaa authorization network`.
5. Un message RADIUS envoyé par le serveur vers l'équipement réseau pour modifier une session en cours : réauthentifier, déconnecter, changer ses droits.
6. Sur le switch : `show authentication sessions interface … details` (méthode, état, VLAN), `debug dot1x`, `debug radius`. Dans ISE : *Live Logs* (motif et étapes), *Live Sessions*. Puis le poste : supplicant actif, identifiants, certificat. Et vérifier que les trames EAPOL arrivent bien au switch.
