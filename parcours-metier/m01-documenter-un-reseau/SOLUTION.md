# Solution du module M.01 · Documenter un réseau

Le réseau du cabinet, tel qu'il est à la fin du module (noms et descriptions normalisés) :

![Topologie du module M.01](topology.svg)

Le livrable principal est le [dossier réseau du cabinet Durand](dossier-reseau-durand.md). Cette page explique comment on y arrive.

## Partie 1 : le point d'entrée

### Tâche 1

```
admin@admin:~$ ip route
default via <passerelle du Cloud0> dev ens4 proto dhcp ...
10.0.0.0/8 via 10.10.99.1 dev ens3 proto static
10.10.99.0/24 dev ens3 proto kernel scope link src 10.10.99.10
admin@admin:~$ ping -c1 10.10.99.1 >/dev/null; ip neigh show 10.10.99.1
10.10.99.1 dev ens3 lladdr aa:bb:cc:00:xx:xx REACHABLE
admin@admin:~$ nmap -sn 10.10.99.0/24
Nmap scan report for 10.10.99.1   Host is up
Nmap scan report for 10.10.99.10  Host is up
Nmap scan report for 10.10.99.11  Host is up
Nmap scan report for 10.10.99.12  Host is up
Nmap scan report for 10.10.99.13  Host is up
```

Pour le réseau du cabinet, la passerelle d'ADMIN est `10.10.99.1` (la route par défaut d'ADMIN part vers le Cloud0, c'est l'outillage du lab). Le balayage trouve quatre adresses en plus de la tienne : la passerelle et trois équipements qui ont une adresse dans le VLAN d'administration. Ce ne sont pas forcément tous les équipements (un routeur n'a pas d'adresse dans ce VLAN), et le balayage ne dit rien de ce qu'ils sont.

Les noms des interfaces d'ADMIN (`ens3`, `ens4`) dépendent de l'image Ubuntu : le script de préparation les prend dans l'ordre.

### Tâche 2 : la boîte à outils

| Question | Commande(s) | Ce qu'on en tire |
|---|---|---|
| Qu'est-ce que c'est ? | `show version`, `show inventory` | Modèle, version, numéro de série (`Processor board ID`), durée de fonctionnement, raison du dernier redémarrage |
| Qui sont ses voisins ? | `show cdp neighbors [detail]`, `show lldp neighbors [detail]` | Nom, plateforme, port local et port distant, adresse d'administration du voisin |
| Quelles adresses ? | `show ip interface brief`, `show ip interface \| include line protocol\|Internet address` | Adresses et masques, état des interfaces |
| Quels VLAN, quels ports ? | `show vlan brief`, `show interfaces trunk`, `show interfaces status`, `show interfaces description` | VLAN existants et ports d'accès, trunks et VLAN qu'ils portent, ports inutilisés |
| Quelles routes ? | `show ip route`, `show ip protocols` | Routage statique ou dynamique, routes par défaut, voisins |
| Quels terminaux ? | `show ip arp`, `show mac address-table`, `show ip dhcp binding` | Correspondances IP - MAC - port, baux distribués |
| Quels services ? | `show running-config` (sections `ip dhcp`, `ip nat`, `crypto`, `interface Tunnel`), `show ip nat translations`, `show crypto session` | DHCP, NAT, VPN, ce qui tourne vraiment |

Une habitude à prendre : `terminal length 0` puis copier les sorties dans un fichier daté. La découverte, c'est d'abord un relevé.

## Partie 2 : la découverte

### Tâche 3

On part de la passerelle :

```
CORE_SW#show cdp neighbors
Device ID        Local Intrfce     Holdtme    Capability  Platform  Port ID
Router           Eth 0/0           ...        R           Linux Uni Eth 0/1
Switch           Eth 0/1           ...        R S I       Linux Uni Eth 0/0
sw-2             Eth 0/2           ...        R S I       Linux Uni Eth 0/0
```

Puis `show cdp neighbors detail` donne l'adresse de chacun ; on se connecte à chaque voisin et on recommence. `sw-2` a lui-même un voisin… nommé `Switch`, sur son port `e0/3`, avec l'adresse `10.10.99.13` : ce n'est **pas** le `Switch` vu depuis le cœur (`10.10.99.11`). Deux équipements portent le même nom, et seul le numéro de série (`show version`) ou l'adresse les distingue.

`Router` a pour voisins le cœur et un équipement de l'opérateur (tâche 5). Aucune liste CDP ne mentionne l'annexe. On la trouve par les routes :

```
Router#show ip route static
S*    0.0.0.0/0 [1/0] via 198.51.100.1
S     10.10.0.0/16 [1/0] via 10.10.255.2
S     10.20.0.0/16 is directly connected, Tunnel0
Router#show interfaces tunnel 0 | include Internet|destination
  Internet address is 10.10.254.1/30
  Tunnel source 198.51.100.2 (Ethernet0/0), destination 198.51.100.6
```

L'autre extrémité du tunnel est donc `10.10.254.2`, que l'on joint en Telnet : c'est le routeur de l'annexe (`annexe`). `show crypto session` confirme que le tunnel est chiffré.

| Nom trouvé | Adresse d'administration | Rôle | Voisins (port local → voisin, port) |
|---|---|---|---|
| `Router` | `10.10.255.1` | Routeur Internet du siège, NAT, VPN | e0/0 → ISP1 e0/0 ; e0/1 → CORE_SW e0/0 ; Tunnel0 → annexe |
| `CORE_SW` | `10.10.99.1` | Cœur L3, passerelles, DHCP | e0/0 → Router e0/1 ; e0/1 → Switch (.11) e0/0 ; e0/2 → sw-2 e0/0 |
| `Switch` | `10.10.99.11` | Accès, étage 1 (PC-COMPTA, ADMIN) | e0/0 → CORE_SW e0/1 |
| `sw-2` | `10.10.99.12` | Accès, étage 2 (PC-ACCUEIL) | e0/0 → CORE_SW e0/2 ; e0/3 → Switch (.13) e0/0 |
| `Switch` | `10.10.99.13` | Accès (imprimante) | e0/0 → sw-2 e0/3 |
| `annexe` | `10.10.254.2` | Routeur de l'annexe, NAT, VPN, DHCP | e0/0 → ISP1 e0/1 ; Tunnel0 → Router |

Six équipements au cabinet, plus le routeur de l'opérateur.

### Tâche 4

Pour un PC qui a obtenu une adresse par DHCP, le serveur DHCP connaît déjà la correspondance :

```
CORE_SW#show ip dhcp binding
IP address      Client-ID/Hardware address  Lease expiration   Type   State
10.10.10.10     0100.5079.6668.xx           ...                Automatic Active
10.10.10.11     0100.5079.6668.yy           ...                Automatic Active
```

L'identifiant client commence par `01` (type Ethernet), suivi de l'adresse MAC du PC (`0050.7966.68xx` pour un VPCS). On suit ensuite la MAC :

```
CORE_SW#show mac address-table address 0050.7966.68xx
  10    0050.7966.68xx    DYNAMIC     Et0/1        <- trunk vers Switch (.11) : on continue là-bas
Switch#show mac address-table address 0050.7966.68xx
  10    0050.7966.68xx    DYNAMIC     Et0/1        <- port d'accès : trouvé
```

Résultat : PC-COMPTA sur SW-ETG1 e0/1 (VLAN 10), PC-ACCUEIL sur SW-ETG2 e0/1 (VLAN 10), ADMIN sur SW-ETG1 e0/2 (VLAN 99).

L'imprimante a une adresse fixe et ne parle à personne : elle n'est ni dans les baux DHCP, ni dans la table ARP, et sa MAC a expiré des tables des switchs (300 secondes par défaut). Il faut la faire parler :

```
CORE_SW#ping 10.10.30.50
!!!!!
CORE_SW#show ip arp 10.10.30.50
Internet  10.10.30.50      0   0050.7966.68zz  ARPA   Vlan30
CORE_SW#show mac address-table address 0050.7966.68zz     -> Et0/2 (trunk vers sw-2)
sw-2#show mac address-table address 0050.7966.68zz        -> Et0/3 (trunk vers Switch .13)
Switch#show mac address-table address 0050.7966.68zz      -> Et0/1, VLAN 30 : trouvé
```

L'imprimante est sur le switch `10.10.99.13`, celui qu'on ne trouve que par CDP depuis l'étage 2 : le « petit boîtier à l'accueil » du gérant. Pour un sous-réseau entier, `nmap -sn 10.10.30.0/24` depuis ADMIN réveille tous les silencieux d'un coup.

### Tâche 5

Non. Le routeur de l'opérateur n'appartient pas au cabinet : s'y connecter, même avec un mot de passe deviné, est un accès frauduleux à un système (article 323-1 du Code pénal en France), et cela peut aussi rompre le contrat. Le script de découverte refuse d'ailleurs de visiter les adresses hors du périmètre qu'on lui donne.

Ce que CDP en dit reste utile pour le dossier : le nom de l'équipement de l'opérateur et le port sur lequel tu es branché chez lui. C'est précisément ce que demande un support opérateur quand on ouvre un ticket. Beaucoup de politiques de sécurité demandent d'ailleurs de désactiver CDP vers l'extérieur (`no cdp enable` sur l'interface, module M.04) : on voit ici qu'il en dit trop.

### Tâche 6

Avec la passerelle comme seule graine :

```
(venv) admin@admin:~/decouverte$ python3 decouverte.py 10.10.99.1
Utilisateur : admin
...
5 equipement(s), 5 lien(s). Resultats dans inventaire/
  ! Nom en double : `Switch` porte par 2 equipements (10.10.99.11, 10.10.99.13).
  ! Nom hors convention : `CORE_SW` (10.10.99.1).
  ...
```

Il manque le routeur de l'annexe, pour la même raison qu'en tâche 3 : CDP ne passe pas dans le tunnel. Il faut lui donner une seconde graine : `python3 decouverte.py 10.10.99.1 10.10.254.2`. L'outil ne remplace pas la réflexion : il refait vite et sans erreur ce que tu as compris, et il te dit ce qu'il ne voit pas (rubrique « Limites » de l'inventaire).

Il identifie les équipements par leur numéro de série parce que le nom n'est pas fiable (ici, deux `Switch`) et qu'un même équipement peut être atteint par plusieurs adresses (le cœur en a cinq). Le fichier `schema.mmd` se colle tel quel dans un bloc ` ```mermaid ` d'un fichier Markdown sur GitHub, ou sur [mermaid.live](https://mermaid.live).

## Partie 3 : les schémas

### Tâche 7

Le **schéma physique** est celui du début de cette page : équipements, câbles avec les deux noms d'interface, trunks et ports d'accès. Le **schéma logique** est dans le [dossier réseau](dossier-reseau-durand.md#schéma-logique-couche-3) : des sous-réseaux et des routeurs, plus de câbles.

On en fait deux parce qu'ils répondent à deux questions différentes, posées par deux personnes différentes :

- « quel câble débrancher ? » (le technicien sur place) : il faut des ports, et le schéma logique n'en a pas ;
- « pourquoi ce PC ne joint pas ce serveur ? » (l'ingénieur à distance) : il faut des sous-réseaux, des passerelles et des routes, et le schéma physique, chargé de câbles, les noie.

Un schéma qui veut tout dire devient illisible dès le troisième switch. La légende précise ce que veut dire chaque trait (accès, trunk, routé, WAN, tunnel), la date et la version, et la source (relevé du …, NetBox).

## Partie 4 : le plan d'adressage

### Tâche 8

Voir la section 4 du [dossier réseau](dossier-reseau-durand.md#4-plan-dadressage). Points de méthode :

- partir des **blocs** (un `/16` par site ici) avant les sous-réseaux : c'est ce qui permet de résumer les routes et de ne jamais chevaucher ;
- pour chaque sous-réseau, la passerelle et **qui** distribue les adresses (ici deux serveurs DHCP différents, sur des équipements différents) ;
- noter les adresses fixes avec ce qu'elles désignent : sans cela, la prochaine adresse « libre » choisie à la main sera celle de l'imprimante ;
- les adresses publiques et les sous-réseaux de liaison ont leur place dans le plan : ce sont ceux qu'on oublie et qui entrent en conflit au premier VPN avec un partenaire.

### Tâche 9

La liste complète est dans la section 7 du dossier réseau. Les plus importants :

1. **Un seul accès Internet au siège**, et le VPN de l'annexe en dépend aussi : une panne d'ISP1 coupe tout.
2. **Routage statique** : chaque nouveau sous-réseau doit être ajouté sur deux ou trois équipements.
3. **Accès d'administration faibles** : Telnet, un compte partagé, des mots de passe triviaux et lisibles dans la configuration (`enable password`, `username … password`, pas de `service password-encryption`), aucune ACL sur les lignes VTY.
4. **Rien n'est conservé** : ni sauvegarde de configuration, ni Syslog, ni NTP.
5. **SW-ACCUEIL sous un bureau** : sans protection physique ni onduleur, à la merci d'un coup de pied, et c'est le seul chemin vers l'imprimante.
6. **Configuration morte** : le VLAN 20 TELEPHONIE a une passerelle et un pool DHCP mais aucun port ; l'ACL de NAT du siège autorise l'annexe, qui sort pourtant par son propre lien.
7. **Ports inutilisés actifs** dans le VLAN 1 sur tous les switchs.

Le dossier les décrit sans les corriger : chaque correction est un changement, avec ses risques, qu'on planifie (M.02 pour le routage et Internet, M.04 pour la sécurité et l'exploitation). Corriger « au passage » pendant une découverte, c'est fabriquer la panne qu'on ne saura pas expliquer.

## Partie 5 : les conventions

### Tâche 10

Les conventions retenues sont dans la section 5 du dossier réseau. Leur application, par exemple sur le cœur (configurations complètes dans [`configs/solution/`](configs/solution/)) :

```
CORE_SW(config)#hostname SW-COEUR
SW-COEUR(config)#interface Ethernet0/0
SW-COEUR(config-if)# description UPLINK | RTR-SIEGE e0/1
SW-COEUR(config-if)#interface Ethernet0/1
SW-COEUR(config-if)# description TRUNK | SW-ETG1 e0/0
SW-COEUR(config-if)#interface Ethernet0/2
SW-COEUR(config-if)# description TRUNK | SW-ETG2 e0/0
SW-COEUR(config-if)#end
SW-COEUR#write memory
```

| Ancien nom | Nouveau nom |
|---|---|
| `Router` | `RTR-SIEGE` |
| `annexe` | `RTR-ANNEXE` |
| `CORE_SW` | `SW-COEUR` |
| `Switch` (`10.10.99.11`) | `SW-ETG1` |
| `sw-2` | `SW-ETG2` |
| `Switch` (`10.10.99.13`) | `SW-ACCUEIL` |

Avant de renommer en production, on vérifie ce qui dépend du nom :

- la supervision, la collecte Syslog et les outils de sauvegarde qui rangent par nom d'hôte (on garde l'historique sous l'ancien nom, sinon il est perdu) ;
- les clés SSH : une paire générée avec le libellé par défaut porte le nom `hôte.domaine` ; le renommage ne la supprime pas, mais une nouvelle génération créera un autre libellé, et les postes d'administration verront changer l'empreinte du serveur ;
- les certificats (VPN à certificats, HTTPS), dont le nom figure dans le sujet ;
- les noms enregistrés dans le DNS, dans un serveur RADIUS ou TACACS+, dans les inventaires d'Ansible ou des scripts.

Ici, rien de tout cela n'existe encore : le renommage est sans risque, ce qui est une raison de plus de le faire maintenant.

Vérification :

```
SW-COEUR#show cdp neighbors
Device ID        Local Intrfce     Holdtme    Capability  Platform  Port ID
RTR-SIEGE        Eth 0/0           ...
SW-ETG1          Eth 0/1           ...
SW-ETG2          Eth 0/2           ...
SW-COEUR#show interfaces description
Interface      Status         Protocol Description
Et0/0          up             up       UPLINK | RTR-SIEGE e0/1
Et0/1          up             up       TRUNK | SW-ETG1 e0/0
...
```

## Partie 6 : NetBox

### Tâche 11

```
(venv) admin@admin:~$ cd netbox
(venv) admin@admin:~/netbox$ export NETBOX_URL=http://127.0.0.1:8000
(venv) admin@admin:~/netbox$ export NETBOX_TOKEN=<jeton créé dans ton profil NetBox>
(venv) admin@admin:~/netbox$ python3 peupler_netbox.py
== Organisation
  + site Siege
  ...
Bilan : <n> cree(s), 0 modifie(s), 0 inchange(s)
(venv) admin@admin:~/netbox$ python3 peupler_netbox.py | tail -1
Bilan : 0 cree(s), 0 modifie(s), <n> inchange(s)
```

Le fichier [`durand.yaml`](configs/solution/ADMIN/netbox/donnees/durand.yaml) reprend tout le dossier : sites, types d'équipements et leurs ports, rôles, équipements, VLAN, préfixes (blocs et sous-réseaux), plages DHCP, adresses fixes, interfaces avec descriptions, modes et adresses, câbles, et un contexte de configuration qui servira au module M.04. Par rapport au lab 3.21, le script charge en plus les plages d'adresses (`ipam.ip_ranges`) et les adresses fixes non rattachées à une interface, et accepte des trunks sans VLAN natif déclaré.

### Tâche 12

- **Chemin de câbles** : dans NetBox, SW-ACCUEIL, interface `Ethernet0/0`, bouton *Trace* : SW-ACCUEIL e0/0 → SW-ETG2 e0/3. Le chemin s'arrête là : NetBox suit un câble, pas plusieurs sauts ; pour aller jusqu'au cœur, on enchaîne SW-ETG2 e0/0 → SW-COEUR e0/2.
- **Adresses libres** : préfixe `10.10.10.0/24` : l'onglet *IP Ranges* montre la plage DHCP `10.10.10.10 - 10.10.10.254`, l'onglet *IP Addresses* les adresses libres. Avec la convention du dossier, seules `.2` à `.9` sont à attribuer à la main (équipements) ; le reste appartient au DHCP, même si NetBox ne connaît pas les baux.
- **Plage de l'annexe** : *IPAM → IP Ranges*, `10.20.10.10 - 10.20.10.254`.
- **Imprimante** : *IPAM → IP Addresses*, `10.10.30.50/24`, avec sa description et son nom DNS.

Qui écrit dans NetBox : l'équipe réseau seulement (ici, toi), avec un compte nominatif, et des jetons d'API en lecture seule pour les outils qui ne font que lire. Quand : NetBox fait partie de chaque changement. Deux pratiques existent :

- **documenter après** : la mise à jour de NetBox est une étape de clôture du changement (le gabarit de M.02 la prévoit). Simple, mais NetBox décrit ce qui **a été fait** et dérive au premier oubli ;
- **décrire avant** : on modifie NetBox d'abord (l'état voulu), puis on configure le réseau à partir de NetBox, à la main ou par l'automatisation (lab 3.22). NetBox devient la source de vérité, et un contrôle régulier des écarts (lab 3.21) dit qui s'est trompé.

Au cabinet, on commence par la première, et l'audit du module M.04 vérifiera l'écart entre NetBox et le réseau.

## Partie 7 : le dossier réseau

### Tâche 13

Voir le [dossier réseau du cabinet Durand](dossier-reseau-durand.md). Ce qui fait un bon dossier :

- la section **urgence** en premier : qui appeler, quel contrat, où sont les sauvegardes et les identifiants (l'emplacement, jamais les mots de passe), et la marche à suivre pour la panne la plus probable ;
- des **tableaux** plutôt que de la prose : on cherche une adresse, on ne lit pas un roman ;
- les **risques** connus, avec un responsable et une échéance : c'est ce qui transforme une description en plan de travail (et ce qui protège celui qui l'a écrit, le jour où le risque se réalise) ;
- une **version**, une **date** et une **revue** prévue : un dossier sans date ne vaut rien.

## Questions d'entretien : éléments de réponse

1. Je ne touche à rien. Je récupère ce qui existe (mots de passe, contrats, factures, anciens schémas), je trouve un point d'entrée, puis je découvre de proche en proche (CDP ou LLDP, routes, ARP, MAC, DHCP), en relevant tout dans des fichiers datés. Ensuite, schémas, plan d'adressage, liste des risques, et seulement alors des changements planifiés.
2. Adresse IP → MAC par la table ARP de la passerelle (ou le bail DHCP), puis la MAC de switch en switch avec `show mac address-table address`, jusqu'à un port d'accès. Si l'équipement est silencieux, un ping depuis la passerelle le réveille.
3. Le physique montre les équipements, les câbles et les ports (couches 1 et 2) ; le logique montre les sous-réseaux, les passerelles, le routage, les tunnels et le NAT (couche 3). Deux publics, deux questions.
4. Les blocs par site, les sous-réseaux avec VLAN, passerelle, plage DHCP et serveur, les adresses fixes et ce qu'elles désignent, les liaisons, les adresses publiques, les conventions d'attribution.
5. CDP est propre à Cisco, LLDP est normalisé (IEEE 802.1AB) et multi-constructeur. Utiles à l'intérieur pour l'exploitation et la téléphonie ; à couper vers l'extérieur (opérateur, ports d'accès publics) parce qu'ils révèlent modèle, version et adressage.
6. Parce qu'elle est mise à jour après coup, à la main, quand on y pense. La parade : la mise à jour fait partie de la procédure de changement, une source de vérité (NetBox) d'où l'on déduit la configuration, et un contrôle automatique des écarts.
