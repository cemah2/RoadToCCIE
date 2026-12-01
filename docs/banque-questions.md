# Banque de questions d'entretien

Toutes les questions d'entretien du workbook, avec leur réponse repliée. Générée par `tools/revision.py questions` à partir des labs : la version de référence reste celle de chaque lab.

Comment s'en servir : choisis un tome, lis la question, **réponds à voix haute** avant d'ouvrir la réponse, puis note la question dans ton [journal](modeles/journal-de-lab.md) si tu as hésité. Le fichier [`banque-questions.tsv`](banque-questions.tsv) s'importe dans Anki (champs séparés par une tabulation : question, réponse, étiquettes) pour une révision espacée.

| Partie | Questions |
|---|---|
| [Tome 0 · Fondations](#tome-0-fondations) | 18 |
| [Tome 1 · CCNA](#tome-1-ccna) | 142 |
| [Tome 2 · CCNP Enterprise](#tome-2-ccnp-enterprise) | 240 |
| [Tome 3 · CCIE et au-delà](#tome-3-ccie-et-au-delà) | 162 |
| [Tome 4 · Objectif CCIE](#tome-4-objectif-ccie) | 77 |
| [Parcours Métier](#parcours-métier) | 24 |

## Tome 0 · Fondations

### 0.01 · [Prise en main d'EVE-NG et réseau de management](../tome-0-fondations/0.01-prise-en-main-eve/)

1. Quelle est la différence entre un hyperviseur de type 1 et de type 2 ?
   <details><summary>Réponse</summary>

   Un hyperviseur de **type 1** s'exécute directement sur le matériel (ESXi, Proxmox/KVM, Hyper-V). Un hyperviseur de **type 2** s'exécute comme une application d'un système d'exploitation (VirtualBox, VMware Workstation).

   </details>
2. Quelle est la différence entre une VM et un conteneur ?
   <details><summary>Réponse</summary>

   Une **VM** virtualise une machine complète, avec son propre noyau. Un **conteneur** isole des processus qui partagent le noyau de l'hôte : il est plus léger et démarre plus vite, mais il est moins isolé.

   </details>
3. Pourquoi les équipements réseau ont-ils souvent une interface ou un VRF de management dédié ?
   <details><summary>Réponse</summary>

   Pour garder l'accès aux équipements en cas de panne de production, isoler les flux d'administration (sécurité) et séparer les tables de routage (VRF de management).

   </details>

[Solution complète](../tome-0-fondations/0.01-prise-en-main-eve/SOLUTION.md)

### 0.02 · [La CLI Cisco IOS-XE](../tome-0-fondations/0.02-cli-ios-xe/)

1. Quelle est la différence entre `enable password` et `enable secret` ?
   <details><summary>Réponse</summary>

   `enable password` est stocké en clair (ou en type 7). `enable secret` est haché, et c'est lui qui l'emporte si les deux existent.

   </details>
2. Pourquoi le type 7 n'est-il pas un vrai chiffrement ?
   <details><summary>Réponse</summary>

   Le **type 7** est un encodage réversible, avec une clé publique connue. Ce n'est pas un hachage.

   </details>
3. Différence entre running-config et startup-config ? Que se passe-t-il au redémarrage si l'on n'a pas enregistré ?
   <details><summary>Réponse</summary>

   La **running-config** est la configuration active, en RAM. La **startup-config** est chargée au démarrage, depuis la NVRAM. Sans enregistrement, toute modification est perdue au redémarrage.

   </details>
4. Pourquoi SSH plutôt que telnet ?
   <details><summary>Réponse</summary>

   **Telnet** transmet tout en clair, mots de passe compris (tu le verras dans Wireshark au lab 0.03). **SSH** chiffre et authentifie la session.

   </details>
5. Comment revenir rapidement à une configuration précédente sur IOS-XE ?
   <details><summary>Réponse</summary>

   `archive` associé à `configure replace`, ou en préventif `configure terminal revert timer` suivi de `configure confirm`.

   </details>

[Solution complète](../tome-0-fondations/0.02-cli-ios-xe/SOLUTION.md)

### 0.03 · [Analyser le trafic avec Wireshark](../tome-0-fondations/0.03-wireshark/)

1. Que contient un en-tête Ethernet II ?
   <details><summary>Réponse</summary>

   Adresse MAC de destination (6 octets), adresse MAC source (6 octets), EtherType (2 octets), puis les données et le FCS (4 octets, généralement absent des captures). En 802.1Q, une étiquette de 4 octets s'insère après l'adresse MAC source.

   </details>
2. Pourquoi les adresses MAC changent-elles à chaque saut, et pas les adresses IP ?
   <details><summary>Réponse</summary>

   Les adresses **MAC** n'ont de sens que sur un segment : chaque routeur reconstruit la trame pour le segment suivant. Les adresses **IP** identifient les extrémités de bout en bout.

   </details>
3. Comment fonctionne traceroute ?
   <details><summary>Réponse</summary>

   Il envoie des sondes avec un TTL croissant. Chaque routeur qui fait tomber le TTL à 0 renvoie un ICMP *Time exceeded*, ce qui révèle son adresse.

   </details>
4. Décrivez la poignée de main TCP.
   <details><summary>Réponse</summary>

   SYN (le client propose son numéro de séquence initial), SYN-ACK (le serveur accuse réception et propose le sien), ACK (le client confirme). La session est alors établie dans les deux sens.

   </details>
5. Quelle est la différence entre un filtre de capture et un filtre d'affichage ?
   <details><summary>Réponse</summary>

   Le **filtre de capture** (BPF) décide de ce qui est enregistré : on ne peut pas revenir en arrière. Le **filtre d'affichage** masque des paquets déjà capturés et peut être changé à volonté.

   </details>

[Solution complète](../tome-0-fondations/0.03-wireshark/SOLUTION.md)

### 0.04 · [Linux pour l'ingénieur réseau](../tome-0-fondations/0.04-linux-reseau/)

1. Quelle commande Linux remplace `ifconfig`, `route` et `arp` ?
   <details><summary>Réponse</summary>

   La suite **iproute2** : `ip addr`, `ip route` et `ip neigh` (et `ss` remplace `netstat`).

   </details>
2. Différence entre `ss -tlnp` et `ss -tn` ?
   <details><summary>Réponse</summary>

   `ss -tlnp` liste les sockets TCP **en écoute**, avec le processus. `ss -tn` liste les connexions TCP **établies**.

   </details>
3. Pourquoi préférer SCP ou SFTP à TFTP ou FTP ?
   <details><summary>Réponse</summary>

   **SCP et SFTP** chiffrent les données et les identifiants, et authentifient le serveur. TFTP n'a aucune authentification ; FTP transmet les identifiants en clair.

   </details>
4. À quoi sert le fichier `known_hosts` de SSH ?
   <details><summary>Réponse</summary>

   **known_hosts** mémorise l'empreinte de la clé de chaque serveur déjà contacté, pour détecter un changement suspect.

   </details>
5. Comment vérifier en une commande qu'un service écoute bien sur un port ?
   <details><summary>Réponse</summary>

   `ss -tlnp | grep :22` sur le serveur. À distance : `nc -zv hôte 22`, `nmap -p 22 hôte`, ou un petit script Python.

   </details>

[Solution complète](../tome-0-fondations/0.04-linux-reseau/SOLUTION.md)

## Tome 1 · CCNA

### 1.01 · [VLAN, trunks 802.1Q et CDP/LLDP](../tome-1-ccna/1.01-vlans-trunks/)

1. Quelle est la différence entre un port d'accès et un port trunk ?
   <details><summary>Réponse</summary>

   Un **port d'accès** appartient à un seul VLAN et transmet des trames sans étiquette. Un **port trunk** transporte plusieurs VLAN en ajoutant une étiquette 802.1Q de 4 octets, sauf pour le VLAN natif.

   </details>
2. À quoi sert le VLAN natif ? Pourquoi éviter le VLAN 1 ?
   <details><summary>Réponse</summary>

   Le **VLAN natif** transporte les trames non étiquetées sur un trunk. On évite le VLAN 1 parce qu'il est utilisé par défaut partout, qu'il transporte des protocoles de contrôle, et qu'un VLAN natif utilisé par des hôtes rend possible le *VLAN hopping* par double étiquetage.

   </details>
3. Pourquoi désactiver DTP sur les ports d'accès ?
   <details><summary>Réponse</summary>

   DTP permet à un poste de **négocier un trunk** et d'accéder à tous les VLAN. On fige les ports en accès et on coupe la négociation.

   </details>
4. Quelle est la différence entre « VLAN autorisé » et « VLAN actif » sur un trunk ?
   <details><summary>Réponse</summary>

   **Autorisé** = permis par la configuration du trunk. **Actif** = autorisé **et** présent dans la base VLAN du switch.

   </details>
5. CDP ou LLDP : lequel choisir dans un réseau multi-constructeur, et pourquoi ?
   <details><summary>Réponse</summary>

   **LLDP**, parce qu'il est normalisé IEEE et supporté par tous les constructeurs. CDP reste utile dans un parc 100 % Cisco, car il donne quelques informations supplémentaires.

   </details>

[Solution complète](../tome-1-ccna/1.01-vlans-trunks/SOLUTION.md)

### 1.02 · [Routage inter-VLAN : router-on-a-stick puis switch L3](../tome-1-ccna/1.02-inter-vlan/)

1. Quels sont les avantages et les inconvénients du router-on-a-stick ?
   <details><summary>Réponse</summary>

   **Router-on-a-stick** : simple et économique, il ne demande qu'un routeur et un lien. En revanche, tout le trafic inter-VLAN passe dans un seul lien et dans le processeur du routeur, et ce lien est un point unique de défaillance.

   </details>
2. Qu'est-ce qu'une SVI, et quand passe-t-elle *up/up* ?
   <details><summary>Réponse</summary>

   Une **SVI** est l'interface de niveau 3 d'un VLAN sur un switch. Elle est up/up si le VLAN existe et qu'au moins un port du VLAN (accès ou trunk) est en état forwarding.

   </details>
3. Quelle est la différence entre une SVI et un port routé (`no switchport`) ?
   <details><summary>Réponse</summary>

   Une **SVI** sert de passerelle à un VLAN, potentiellement présent sur plusieurs ports. Un **port routé** est un lien de niveau 3 point à point, sans VLAN ni Spanning Tree, idéal entre deux équipements de niveau 3.

   </details>
4. Pourquoi faut-il `ip routing` sur un switch, alors qu'un routeur route par défaut ?
   <details><summary>Réponse</summary>

   Sur un switch multicouche, le routage est désactivé par défaut pour qu'il se comporte comme un simple switch : `ip routing` l'active. Sur un routeur, `ip routing` est actif par défaut.

   </details>
5. Quel est le risque d'une route de résumé trop large ?
   <details><summary>Réponse</summary>

   Une route de résumé trop large attire du trafic vers des réseaux qui n'existent pas, ou qui existent ailleurs, d'où des trous noirs et du routage asymétrique. Sur l'équipement qui fait le résumé, on ajoute souvent une route vers `Null0` pour éviter les boucles. On le verra avec OSPF et EIGRP.

   </details>

[Solution complète](../tome-1-ccna/1.02-inter-vlan/SOLUTION.md)

### 1.03 · [Spanning Tree : Rapid PVST+ et protections](../tome-1-ccna/1.03-rapid-pvst/)

1. Comment le pont racine est-il élu ? Comment forcer le choix ?
   <details><summary>Réponse</summary>

   Le **pont racine** est le switch qui a le plus petit Bridge ID (priorité, puis adresse MAC). On force le choix en baissant la priorité (`spanning-tree vlan X priority`) sur le switch voulu, et on prévoit un secondaire.

   </details>
2. Quelle est la différence entre un port *Alternate* et un port *Backup* ?
   <details><summary>Réponse</summary>

   Un port **Alternate** est un chemin de secours vers la racine via un **autre** switch. Un port **Backup** est un second port sur le **même** segment que le port désigné du même switch (cas d'un hub ou d'un câble en boucle sur soi-même).

   </details>
3. Pourquoi Rapid PVST+ converge-t-il plus vite que PVST+ ?
   <details><summary>Réponse</summary>

   **RSTP** précalcule les ports de secours (Alternate et Backup) et utilise une négociation *proposal/agreement* sur les liens point à point au lieu d'attendre des temporisateurs. Les ports edge passent immédiatement en forwarding.

   </details>
4. Différence entre BPDU Guard et Root Guard ? Où place-t-on chacun ?
   <details><summary>Réponse</summary>

   **BPDU Guard** coupe un port qui reçoit **n'importe quelle** BPDU : on le met sur les ports d'accès. **Root Guard** ne bloque que les BPDU **supérieures**, pour empêcher un équipement en aval de devenir racine : on le met sur les ports de distribution vers l'accès.

   </details>
5. Que se passe-t-il si on active PortFast sur un port relié à un switch ?
   <details><summary>Réponse</summary>

   Avec PortFast, le port passe immédiatement en forwarding sans phase d'écoute. Relié à un switch, il peut créer une **boucle temporaire** (tempête de diffusion) avant que Spanning Tree ne réagisse. Sur IOS, un port PortFast qui reçoit une BPDU perd son statut edge, mais le mal peut déjà être fait : d'où BPDU Guard.

   </details>

[Solution complète](../tome-1-ccna/1.03-rapid-pvst/SOLUTION.md)

### 1.04 · [EtherChannel : LACP, PAgP et statique, en L2 et en L3](../tome-1-ccna/1.04-etherchannel/)

1. Quels paramètres doivent être identiques sur les membres d'un EtherChannel ?
   <details><summary>Réponse</summary>

   Vitesse et duplex, mode du port (accès ou trunk), VLAN d'accès ou VLAN natif, VLAN autorisés, encapsulation, et le type (L2 ou L3).

   </details>
2. LACP ou PAgP : lequel choisir et pourquoi ?
   <details><summary>Réponse</summary>

   **LACP**, parce qu'il est normalisé et interopérable avec tous les constructeurs (serveurs, hyperviseurs, pare-feu). PAgP ne se justifie que dans un parc Cisco ancien.

   </details>
3. Un EtherChannel de 2 liens à 1 Gb/s permet-il à un seul flux d'atteindre 2 Gb/s ?
   <details><summary>Réponse</summary>

   **Non** : un flux est haché sur un seul lien. Le gain est global, sur l'ensemble des flux, et la redondance est immédiate.

   </details>
4. Différence entre EtherChannel L2 et L3 ?
   <details><summary>Réponse</summary>

   En **L2**, le Port-channel est un port de switch (accès ou trunk) qui participe aux VLAN et à Spanning Tree. En **L3**, c'est une interface routée avec une adresse IP, typiquement entre deux équipements de niveau 3.

   </details>
5. Pourquoi le mode `on` est-il déconseillé ?
   <details><summary>Réponse</summary>

   Sans protocole, aucun contrôle n'est fait de l'autre côté : une erreur de câblage ou de configuration n'est pas détectée et peut provoquer une boucle ou une perte de trafic. LACP détecte ces erreurs et retire les liens défaillants.

   </details>

[Solution complète](../tome-1-ccna/1.04-etherchannel/SOLUTION.md)

### 1.05 · [Adressage IPv4/IPv6 et routage statique](../tome-1-ccna/1.05-adressage-statique/)

1. Qu'est-ce que la distance administrative ? Citez celles du connecté, du statique et d'OSPF.
   <details><summary>Réponse</summary>

   La **distance administrative** mesure la confiance accordée à la source d'une route, pour départager deux sources qui annoncent **le même préfixe** : connecté 0, statique 1, eBGP 20, EIGRP 90, OSPF 110, RIP 120, iBGP 200.

   </details>
2. Comment un routeur choisit-il entre `10.0.0.0/8` et `10.1.0.0/16` pour joindre 10.1.2.3 ?
   <details><summary>Réponse</summary>

   Le routeur applique la **correspondance la plus longue** : `10.1.0.0/16` l'emporte sur `10.0.0.0/8` pour 10.1.2.3.

   </details>
3. Qu'est-ce qu'une route statique flottante ? Dans quels cas ne bascule-t-elle pas ?
   <details><summary>Réponse</summary>

   Une **route statique flottante** a une distance administrative supérieure à la route principale : elle ne s'installe que si la principale disparaît. Elle ne bascule pas si la panne n'est pas visible localement : lien qui reste *up* côté routeur, panne plus loin sur le chemin, voisin planté.

   </details>
4. Pourquoi une route IPv6 vers une adresse link-local exige-t-elle l'interface de sortie ?
   <details><summary>Réponse</summary>

   Une adresse **link-local** n'est unique que sur un lien : la même adresse `FE80::2` peut exister derrière chaque interface. Le routeur doit donc savoir sur quelle interface la chercher.

   </details>
5. SLAAC : comment un hôte obtient-il son préfixe et sa passerelle ?
   <details><summary>Réponse</summary>

   **SLAAC** : le routeur envoie des annonces RA (périodiquement, ou en réponse à un RS de l'hôte) qui contiennent le préfixe /64. L'hôte construit son identifiant d'interface (EUI-64 ou aléatoire) et prend comme passerelle l'adresse **link-local source** de la RA.

   </details>

[Solution complète](../tome-1-ccna/1.05-adressage-statique/SOLUTION.md)

### 1.06 · [OSPFv2 en zone unique](../tome-1-ccna/1.06-ospfv2/)

1. Citez les états d'une adjacence OSPF dans l'ordre.
   <details><summary>Réponse</summary>

   *Down → (Attempt) → Init → 2-Way → ExStart → Exchange → Loading → Full.*

   </details>
2. Pourquoi un DR sur un réseau multi-accès ? Comment est-il élu ?
   <details><summary>Réponse</summary>

   Le **DR** évite que chaque routeur établisse une adjacence complète avec tous les autres (n×(n−1)/2 adjacences). Chacun ne synchronise sa base qu'avec le DR et le BDR. Élection : la plus haute priorité d'interface, puis le plus haut router-id. Elle n'est pas préemptive.

   </details>
3. Pourquoi deux routeurs *DROTHER* restent-ils en `2WAY` ?
   <details><summary>Réponse</summary>

   Deux **DROTHER** n'échangent pas leur base de données : ils se contentent de se voir (2-Way). Tout passe par le DR et le BDR.

   </details>
4. Comment OSPF calcule-t-il le coût d'une interface ? Pourquoi changer la bande passante de référence ?
   <details><summary>Réponse</summary>

   **Coût = bande passante de référence / bande passante de l'interface**, avec un minimum de 1. Avec la référence par défaut (100 Mb/s), tous les liens à 100 Mb/s et plus coûtent 1 : on augmente la référence pour distinguer les liens rapides.

   </details>
5. Que signifie `O*E2` dans une table de routage ?
   <details><summary>Réponse</summary>

   `O` = OSPF, `*` = candidate par défaut, `E2` = route externe de type 2 (métrique fixe, sans ajout du coût interne).

   </details>

[Solution complète](../tome-1-ccna/1.06-ospfv2/SOLUTION.md)

### 1.07 · [Services IP : DHCP et relais, DNS, NTP, Syslog](../tome-1-ccna/1.07-services-ip/)

1. Décris les quatre messages d'un échange DHCP (DORA).
   <details><summary>Réponse</summary>

   **Discover** (le client cherche un serveur, en diffusion), **Offer** (le serveur propose une adresse), **Request** (le client demande l'adresse proposée, en diffusion pour informer les autres serveurs), **Ack** (le serveur confirme et attribue le bail).

   </details>
2. Pourquoi faut-il un relais DHCP, et que contient le champ *giaddr* ?
   <details><summary>Réponse</summary>

   Les messages DHCP du client sont des diffusions, qui ne traversent pas les routeurs. Le relais les convertit en unicast vers le serveur. Le **giaddr** contient l'adresse de l'interface du relais côté client, ce qui permet au serveur de choisir le pool et de savoir où renvoyer la réponse.

   </details>
3. Que signifie la strate NTP ? Pourquoi authentifier NTP ?
   <details><summary>Réponse</summary>

   La **strate** est la distance à une horloge de référence : 0 pour l'horloge atomique ou GPS, 1 pour le serveur qui y est directement relié, etc. On authentifie NTP pour empêcher qu'un attaquant fausse l'heure, ce qui casserait les certificats, la corrélation des journaux et l'authentification Kerberos.

   </details>
4. Citez les 8 niveaux de sévérité Syslog. Que contient un `logging trap warnings` ?
   <details><summary>Réponse</summary>

   0 emergency, 1 alert, 2 critical, 3 error, 4 warning, 5 notification, 6 informational, 7 debugging. `logging trap warnings` envoie les niveaux **0 à 4**.

   </details>
5. Pourquoi émettre Syslog et NTP depuis une loopback ?
   <details><summary>Réponse</summary>

   Une **loopback** ne tombe jamais tant que le routeur fonctionne, et elle identifie l'équipement de façon stable : une seule adresse dans les filtres et les journaux du serveur, quel que soit le chemin emprunté.

   </details>

[Solution complète](../tome-1-ccna/1.07-services-ip/SOLUTION.md)

### 1.08 · [NAT statique, NAT dynamique et PAT](../tome-1-ccna/1.08-nat-pat/)

1. Quelle est la différence entre NAT statique, NAT dynamique et PAT ?
   <details><summary>Réponse</summary>

   **Statique** : correspondance fixe 1:1, dans les deux sens (publier un serveur). **Dynamique** : 1:1 temporaire, piochée dans un pool, uniquement à l'initiative de l'intérieur. **PAT** : N:1, plusieurs hôtes derrière une seule adresse, distingués par les ports.

   </details>
2. Définissez *inside local* et *inside global*.
   <details><summary>Réponse</summary>

   **Inside local** : l'adresse réelle de l'hôte interne, telle que configurée sur l'hôte. **Inside global** : l'adresse qui représente cet hôte vu de l'extérieur.

   </details>
3. Comment le PAT distingue-t-il deux postes qui utilisent la même adresse publique ?
   <details><summary>Réponse</summary>

   Par le couple **adresse + port source** (ou identifiant ICMP), que le routeur réécrit au besoin pour garantir l'unicité, et qu'il conserve dans sa table de traductions.

   </details>
4. Pourquoi la NAT casse-t-elle certains protocoles (FTP actif, SIP, IPsec sans NAT-T) ?
   <details><summary>Réponse</summary>

   Ces protocoles transportent des adresses IP **dans leurs données applicatives** (FTP en mode PORT, SIP/SDP), ou protègent l'en-tête par une signature (IPsec AH, ESP sans encapsulation UDP). La NAT doit alors inspecter le contenu (ALG) ou le protocole doit s'adapter (NAT-T, UDP 4500).

   </details>
5. La NAT est-elle un mécanisme de sécurité ?
   <details><summary>Réponse</summary>

   **Non**, ce n'est pas un pare-feu. Le PAT a un effet de bord protecteur (pas de connexion entrante sans traduction existante), mais il ne filtre ni n'inspecte rien. Une redirection de port expose le service sans aucun contrôle. La sécurité vient des ACL et des pare-feu (labs 1.09 et Tome 3).

   </details>

[Solution complète](../tome-1-ccna/1.08-nat-pat/SOLUTION.md)

### 1.09 · [Listes de contrôle d'accès IPv4](../tome-1-ccna/1.09-acl/)

1. Quelle est la différence entre une ACL standard et une ACL étendue ? Où place-t-on chacune ?
   <details><summary>Réponse</summary>

   La **standard** ne filtre que sur l'adresse source : on la place près de la destination. L'**étendue** filtre sur la source, la destination, le protocole et les ports : on la place près de la source.

   </details>
2. Combien d'ACL peut-on appliquer sur une interface ?
   <details><summary>Réponse</summary>

   **Une par protocole (IPv4, IPv6), par sens (in, out), par interface.**

   </details>
3. Que contient la dernière ligne, invisible, de toute ACL IPv4 ?
   <details><summary>Réponse</summary>

   `deny ip any any`, le refus implicite. On ajoute souvent un `deny ip any any log` explicite pour voir ce qui est refusé.

   </details>
4. Une ACL sortante filtre-t-elle le trafic émis par le routeur lui-même ?
   <details><summary>Réponse</summary>

   **Non** : une ACL sortante ne s'applique qu'au trafic qui traverse le routeur, pas à celui qu'il génère.

   </details>
5. Comment modifier une ligne d'une ACL en production sans couper le trafic ?
   <details><summary>Réponse</summary>

   Avec les **numéros de séquence** : `ip access-list extended NOM`, puis `no <n°>` ou `<n°> permit …`. La modification s'applique ligne par ligne, sans fenêtre où l'ACL est vide.

   </details>
6. Que signifie le masque générique `0.0.0.255` ? Et `0.0.1.255` ?
   <details><summary>Réponse</summary>

   `0.0.0.255` : les 24 premiers bits doivent correspondre, le dernier octet est libre (un /24). `0.0.1.255` : un /23, par exemple `192.168.0.0 0.0.1.255` pour `192.168.0.0` à `192.168.1.255`.

   </details>

[Solution complète](../tome-1-ccna/1.09-acl/SOLUTION.md)

### 1.10 · [Accès sécurisé : SSH, AAA local et RADIUS](../tome-1-ccna/1.10-aaa-radius/)

1. Que signifient les trois A de AAA ?
   <details><summary>Réponse</summary>

   **Authentication** (qui es-tu ?), **Authorization** (qu'as-tu le droit de faire ?), **Accounting** (qu'as-tu fait ?).

   </details>
2. RADIUS ou TACACS+ : lequel choisir pour administrer des équipements réseau, et pourquoi ?
   <details><summary>Réponse</summary>

   **TACACS+** pour l'administration des équipements : il chiffre tout le paquet et peut autoriser et tracer chaque commande. **RADIUS** pour l'accès des utilisateurs au réseau (802.1X, VPN), car c'est une norme ouverte prise en charge partout.

   </details>
3. Dans `aaa authentication login default group RADIUS local`, quand la base locale est-elle utilisée ?
   <details><summary>Réponse</summary>

   Uniquement si **aucun serveur RADIUS ne répond**. Un refus du serveur est définitif.

   </details>
4. Pourquoi fixer l'adresse source des requêtes RADIUS sur une loopback ?
   <details><summary>Réponse</summary>

   Pour présenter une **adresse stable**, indépendante du chemin et de l'état des interfaces physiques, et ne déclarer qu'un client par équipement sur le serveur.

   </details>
5. Quelle est la différence entre `enable password` et `enable secret` ? Et entre les types 7 et 9 ?
   <details><summary>Réponse</summary>

   `enable password` stocke le mot de passe en clair (type 0) ou brouillé (type 7, réversible). `enable secret` stocke une empreinte : type 5 (MD5, obsolète), 8 (PBKDF2) ou 9 (scrypt, recommandé).

   </details>
6. Pourquoi SSH plutôt que Telnet ?
   <details><summary>Réponse</summary>

   Telnet transmet tout **en clair**, mot de passe compris (lab 0.03). SSH chiffre la session et authentifie le serveur par sa clé.

   </details>

[Solution complète](../tome-1-ccna/1.10-aaa-radius/SOLUTION.md)

### 1.11 · [Sécurité L2 : DHCP snooping, DAI et port-security](../tome-1-ccna/1.11-securite-l2/)

1. Comment fonctionne une attaque par serveur DHCP pirate ? Et une attaque par épuisement DHCP (*starvation*) ?
   <details><summary>Réponse</summary>

   **Serveur pirate** : l'attaquant répond plus vite que le vrai serveur et s'impose comme passerelle ou DNS (interception, déni de service). **Épuisement** : l'attaquant envoie des milliers de requêtes avec de fausses adresses MAC pour vider le pool du vrai serveur. Souvent, il le fait juste avant de lancer son serveur pirate.

   </details>
2. Quel est le rôle d'un port de confiance en DHCP snooping ?
   <details><summary>Réponse</summary>

   Il est autorisé à émettre des messages de **serveur** DHCP. Les ports non fiables ne peuvent émettre que des messages de client, et leurs baux sont enregistrés dans la table.

   </details>
3. Pourquoi la DAI a-t-elle besoin du DHCP snooping ?
   <details><summary>Réponse</summary>

   La DAI vérifie la correspondance adresse IP / adresse MAC d'un ARP. La référence de ces correspondances, c'est la table des baux construite par le DHCP snooping.

   </details>
4. Quelle est la différence entre les modes de violation `protect`, `restrict` et `shutdown` ?
   <details><summary>Réponse</summary>

   **protect** : rejette les trames en trop, sans rien signaler. **restrict** : les rejette, journalise et compte. **shutdown** : passe le port en err-disabled (défaut).

   </details>
5. Qu'est-ce qu'une adresse MAC *sticky* ?
   <details><summary>Réponse</summary>

   Une adresse MAC apprise dynamiquement puis enregistrée dans la configuration comme si elle avait été saisie à la main. Elle survit à un redémarrage si on sauvegarde.

   </details>
6. Comment remettre en service un port err-disabled ?
   <details><summary>Réponse</summary>

   `shutdown` puis `no shutdown` sur l'interface, après avoir supprimé la cause. Ou automatiquement avec `errdisable recovery cause <cause>`.

   </details>

[Solution complète](../tome-1-ccna/1.11-securite-l2/SOLUTION.md)

### 1.12 · [IPv6 : EUI-64, SLAAC, DHCPv6 et OSPFv3](../tome-1-ccna/1.12-ipv6/)

1. Quelles sont les différences entre une adresse globale, une link-local et une *unique local* ?
   <details><summary>Réponse</summary>

   **Globale** (`2000::/3`) : routable sur Internet. **Link-local** (`FE80::/10`) : valable sur un seul lien, présente sur toute interface IPv6, jamais routée. **Unique local** (`FC00::/7`, en pratique `FD00::/8`) : l'équivalent des adresses privées, routable en interne seulement.

   </details>
2. Comment un poste obtient-il sa passerelle par défaut en IPv6 ?
   <details><summary>Réponse</summary>

   Par les **annonces de routeur** (RA) : la passerelle est l'adresse link-local du routeur qui les émet. Ni SLAAC ni DHCPv6 ne la transmettent autrement.

   </details>
3. Que signifient les drapeaux M et O d'une annonce de routeur ?
   <details><summary>Réponse</summary>

   **M** : utiliser DHCPv6 pour obtenir une adresse. **O** : utiliser DHCPv6 pour les autres paramètres (DNS, domaine).

   </details>
4. Pourquoi n'y a-t-il plus de diffusion (*broadcast*) en IPv6, et qu'est-ce qui remplace ARP ?
   <details><summary>Réponse</summary>

   La diffusion est remplacée par des **groupes multicast** ciblés. ARP est remplacé par **NDP** (ICMPv6 *Neighbor Solicitation* et *Neighbor Advertisement*) vers l'adresse *solicited-node*.

   </details>
5. Pourquoi OSPFv3 utilise-t-il les adresses link-local comme prochains sauts ?
   <details><summary>Réponse</summary>

   Les adjacences se forment sur un lien. L'adresse link-local est toujours présente et stable, même si les adresses globales changent (renumérotation).

   </details>
6. Quelle est la différence entre DHCPv6 avec état et sans état ?
   <details><summary>Réponse</summary>

   **Avec état** : le serveur attribue une adresse et garde le bail (drapeau M). **Sans état** : le poste construit son adresse par SLAAC, et le serveur ne fournit que des informations comme le DNS, sans rien mémoriser (drapeau O).

   </details>

[Solution complète](../tome-1-ccna/1.12-ipv6/SOLUTION.md)

### 1.13 · [Redondance de passerelle : HSRP et VRRP](../tome-1-ccna/1.13-hsrp-vrrp/)

1. À quoi sert un protocole de redondance de premier saut ?
   <details><summary>Réponse</summary>

   À fournir aux postes une **passerelle par défaut toujours disponible**, alors qu'ils ne savent en utiliser qu'une, configurée statiquement ou par DHCP.

   </details>
2. Pourquoi les postes n'ont-ils rien à configurer quand la passerelle bascule ?
   <details><summary>Réponse</summary>

   L'adresse IP **et** la MAC virtuelles restent les mêmes : seul le routeur qui les porte change. Un ARP gratuit met à jour les tables des switchs.

   </details>
3. Quelle est la différence de comportement par défaut entre HSRP et VRRP pour la préemption ?
   <details><summary>Réponse</summary>

   HSRP ne préempte pas par défaut (`standby X preempt` à ajouter). VRRP préempte par défaut.

   </details>
4. Qu'est-ce qu'un « trou noir » en redondance de passerelle, et comment l'éviter ?
   <details><summary>Réponse</summary>

   Le routeur actif perd sa connexion vers l'extérieur mais reste actif sur le LAN : il reçoit le trafic des postes et le jette. On l'évite en **suivant** l'uplink ou la joignabilité d'une destination (`track`, IP SLA) pour baisser la priorité, avec la préemption sur l'autre routeur.

   </details>
5. Comment répartir la charge entre deux routeurs avec HSRP ou VRRP ?
   <details><summary>Réponse</summary>

   Avec **un groupe par VLAN**, dont le routeur actif ou maître alterne. Dans un même VLAN, il faudrait plusieurs groupes et donner des passerelles différentes aux postes. GLBP le fait automatiquement.

   </details>
6. HSRP, VRRP, GLBP : lequel est une norme ouverte ?
   <details><summary>Réponse</summary>

   **VRRP** (RFC 5798). HSRP et GLBP sont des protocoles Cisco.

   </details>

[Solution complète](../tome-1-ccna/1.13-hsrp-vrrp/SOLUTION.md)

### 1.14 · [VPN IPsec site à site : crypto map et VTI](../tome-1-ccna/1.14-vpn-ipsec/)

1. Quels services de sécurité IPsec apporte-t-il ?
   <details><summary>Réponse</summary>

   **Confidentialité** (chiffrement), **intégrité** (les données n'ont pas été modifiées), **authentification** de l'origine (elles viennent bien du pair) et **protection contre le rejeu**.

   </details>
2. Quelle est la différence entre ESP et AH ? Pourquoi AH n'est-il presque plus utilisé ?
   <details><summary>Réponse</summary>

   **ESP** chiffre et authentifie la charge utile. **AH** authentifie le paquet entier, en-tête IP compris, mais ne chiffre rien. Il est incompatible avec la NAT, puisque la modification des adresses invalide son contrôle d'intégrité. ESP couvre presque tous les besoins.

   </details>
3. Que se passe-t-il pendant les échanges IKE_SA_INIT et IKE_AUTH d'IKEv2 ?
   <details><summary>Réponse</summary>

   **IKE_SA_INIT** : choix des algorithmes, échange Diffie-Hellman et nonces, création d'un canal chiffré. **IKE_AUTH** : authentification mutuelle (clé prépartagée ou certificats) et création de la première SA IPsec (*CHILD_SA*) avec ses sélecteurs de trafic.

   </details>
4. Pourquoi faut-il exclure le trafic VPN de la NAT ?
   <details><summary>Réponse</summary>

   Parce que la NAT est appliquée **avant** le chiffrement sur l'interface de sortie. Le paquet traduit ne correspond plus au trafic à protéger, et il part en clair vers Internet.

   </details>
5. Quels sont les avantages d'une VTI sur une crypto map ?
   <details><summary>Réponse</summary>

   Routage dynamique et multicast dans le tunnel, configuration plus simple (plus d'ACL miroir), une interface qui a un état et des compteurs, et qui peut recevoir de la QoS, des ACL ou de la NAT.

   </details>
6. Quelle est la différence entre un VPN site à site et un VPN d'accès distant ?
   <details><summary>Réponse</summary>

   **Site à site** : deux passerelles relient deux réseaux, de façon permanente et invisible pour les utilisateurs. **Accès distant** : un poste isolé, équipé d'un client VPN, se connecte au réseau de l'entreprise, à la demande, avec une authentification individuelle.

   </details>

[Solution complète](../tome-1-ccna/1.14-vpn-ipsec/SOLUTION.md)

### 1.15 · [Un vrai serveur DNS : bind9](../tome-1-ccna/1.15-dns-bind9/)

1. Quelle est la différence entre un serveur DNS faisant autorité et un serveur récursif ?
   <details><summary>Réponse</summary>

   Un serveur **qui fait autorité** détient les données d'une zone et y répond avec le drapeau `aa`. Un serveur **récursif** cherche la réponse pour le compte du client, en interrogeant les serveurs qui font autorité, et la garde en cache.

   </details>
2. À quoi servent les enregistrements SOA, NS, A, AAAA, CNAME, MX et PTR ?
   <details><summary>Réponse</summary>

   **SOA** : paramètres de la zone (serveur primaire, contact, numéro de série, minuteries). **NS** : serveurs qui font autorité. **A** / **AAAA** : nom → IPv4 / IPv6. **CNAME** : alias vers un autre nom. **MX** : serveurs de messagerie du domaine, avec leur priorité. **PTR** : adresse → nom (zones inverses).

   </details>
3. Que se passe-t-il si on oublie d'incrémenter le numéro de série ?
   <details><summary>Réponse</summary>

   Les serveurs secondaires ne voient pas la modification et continuent à servir l'ancienne version de la zone.

   </details>
4. Quel port et quel protocole le DNS utilise-t-il ?
   <details><summary>Réponse</summary>

   UDP 53 pour les requêtes courantes, TCP 53 pour les grandes réponses et les transferts de zone. DNS sur TLS (DoT) utilise TCP 853, et DNS sur HTTPS (DoH) TCP 443.

   </details>
5. Un utilisateur dit « Internet ne marche pas ». Comment déterminer en deux commandes s'il s'agit d'un problème de DNS ?
   <details><summary>Réponse</summary>

   `ping <adresse IP>` d'un site connu : si ça marche, la connectivité est bonne. Puis `nslookup <nom>` (ou `ping <nom>`) : si la résolution échoue, c'est le DNS.

   </details>
6. Pourquoi ne faut-il pas laisser un serveur récursif ouvert à tout Internet ?
   <details><summary>Réponse</summary>

   Il peut servir d'**amplificateur** dans les attaques DDoS par réflexion, et son cache peut être empoisonné plus facilement.

   </details>

[Solution complète](../tome-1-ccna/1.15-dns-bind9/SOLUTION.md)

### 1.16 · [Supervision : Syslog, SNMP et sauvegarde des configurations](../tome-1-ccna/1.16-supervision/)

1. Citez les huit niveaux de gravité Syslog. Quel niveau envoie-t-on en général au serveur ?
   <details><summary>Réponse</summary>

   0 *emergencies*, 1 *alerts*, 2 *critical*, 3 *errors*, 4 *warnings*, 5 *notifications*, 6 *informational*, 7 *debugging*. Le serveur reçoit en général **informational** (6) : tout sauf le débogage.

   </details>
2. Quelle est la différence entre une requête SNMP (*get*, *walk*) et un trap ?
   <details><summary>Réponse</summary>

   Une **requête** est initiée par le superviseur (le poste interroge, UDP 161). Un **trap** est envoyé spontanément par l'équipement quand un événement survient (UDP 162). Les *informs* sont des traps avec accusé de réception.

   </details>
3. Qu'apporte SNMPv3 par rapport à SNMPv2c ?
   <details><summary>Réponse</summary>

   **L'authentification** des requêtes (HMAC SHA) et le **chiffrement** (AES), avec des utilisateurs individuels au lieu d'une communauté partagée qui circule en clair.

   </details>
4. Qu'est-ce qu'une MIB et un OID ?
   <details><summary>Réponse</summary>

   Une **MIB** décrit l'arborescence des informations disponibles. Un **OID** est l'adresse d'une information dans cette arborescence (`1.3.6.1.2.1.1.5.0` = `sysName`).

   </details>
5. Pourquoi utiliser une loopback comme source des journaux et de SNMP ?
   <details><summary>Réponse</summary>

   Une adresse **stable**, toujours active et indépendante du chemin, pour reconnaître l'équipement dans les journaux et pour le filtrer facilement.

   </details>
6. Comment savoir qui a modifié la configuration d'un routeur, et quand ?
   <details><summary>Réponse</summary>

   Avec `archive log config` (et AAA pour avoir des noms d'utilisateur), envoyé au Syslog. Avec TACACS+, la comptabilité des commandes donne la même information sur le serveur (lab 2.28).

   </details>

[Solution complète](../tome-1-ccna/1.16-supervision/SOLUTION.md)

### 1.17 · [Ports d'extrémité et téléphonie IP](../tome-1-ccna/1.17-ports-telephonie/)

1. Comment un téléphone IP et un PC partagent-ils un même port de switch ?
   <details><summary>Réponse</summary>

   Le téléphone a un **mini-switch** intégré. Ses propres trames sont étiquetées avec le VLAN voix, celles du PC branché derrière lui passent sans étiquette. Le port du switch accepte les deux (`access vlan` + `voice vlan`).

   </details>
2. Pourquoi séparer la voix dans un VLAN dédié ?
   <details><summary>Réponse</summary>

   Pour la **qualité de service** (prioriser un trafic sensible à la latence et à la gigue), la **sécurité** (isoler les téléphones des postes) et l'**adressage** (un plan et des options DHCP propres aux téléphones).

   </details>
3. Comment un téléphone Cisco apprend-il son VLAN voix ?
   <details><summary>Réponse</summary>

   Par **CDP** (ou LLDP-MED) : le switch annonce le VLAN voix dans ses messages, puis le téléphone redemande une adresse par DHCP dans ce VLAN.

   </details>
4. À quoi sert l'option DHCP 150 ? Et l'option 66 ?
   <details><summary>Réponse</summary>

   À indiquer l'adresse du serveur **TFTP** où le téléphone télécharge sa configuration et son micrologiciel. L'option 66 est l'équivalent standard (un seul serveur, souvent par nom).

   </details>
5. Quelle est la différence entre PoE, PoE+ et UPoE ?
   <details><summary>Réponse</summary>

   **PoE** (802.3af) : 15,4 W par port. **PoE+** (802.3at) : 30 W. **UPoE** et **802.3bt** : 60 W à 90 W, pour les bornes Wi-Fi récentes, les écrans ou l'éclairage.

   </details>
6. Qu'apporte PortFast sur un port de bureau, et pourquoi l'associer à BPDU Guard ?
   <details><summary>Réponse</summary>

   **PortFast** fait passer le port directement à l'état *forwarding*, sans attendre les 30 s de STP : le PC obtient son adresse DHCP tout de suite. **BPDU Guard** coupe le port si un switch y est branché par erreur, et évite qu'un port d'accès ne crée une boucle.

   </details>

[Solution complète](../tome-1-ccna/1.17-ports-telephonie/SOLUTION.md)

### 1.18 · [Réseaux sans fil : notions RF et contrôleur 9800-CL](../tome-1-ccna/1.18-sans-fil/)

1. Quelles différences entre les bandes de 2,4, 5 et 6 GHz ?
   <details><summary>Réponse</summary>

   **2,4 GHz** : meilleure portée, mais 3 canaux utilisables et beaucoup d'interférences. **5 GHz** : plus de canaux, plus de débit, moins de portée. **6 GHz** (Wi-Fi 6E et 7) : beaucoup de spectre libre, réservé aux clients récents, avec WPA3 obligatoire.

   </details>
2. Qu'est-ce qu'un SSID, un BSSID et un ESSID ?
   <details><summary>Réponse</summary>

   **SSID** : le nom du réseau. **BSSID** : l'adresse MAC de la radio de la borne qui diffuse ce SSID. **ESSID** : un même SSID diffusé par plusieurs bornes, ce qui permet l'itinérance.

   </details>
3. Quel est le rôle d'un contrôleur Wi-Fi ? Que transporte CAPWAP ?
   <details><summary>Réponse</summary>

   Il centralise la configuration, l'authentification, la gestion radio et l'itinérance. CAPWAP transporte le **contrôle** des bornes (UDP 5246, chiffré en DTLS) et, en mode local, les **données** des clients (UDP 5247).

   </details>
4. WPA2-Personnel ou WPA2-Entreprise : lequel choisir en entreprise, et pourquoi ?
   <details><summary>Réponse</summary>

   **WPA2-Entreprise** : un compte par utilisateur, des clés de chiffrement différentes pour chaque session, une révocation individuelle et une traçabilité. Une clé partagée finit toujours par circuler.

   </details>
5. Qu'apporte WPA3 par rapport à WPA2 ?
   <details><summary>Réponse</summary>

   **SAE**, qui remplace la PSK et résiste aux attaques par dictionnaire hors ligne, la protection obligatoire des trames de gestion (PMF), des algorithmes plus robustes en mode Entreprise (suite 192 bits), et OWE pour les réseaux ouverts.

   </details>
6. Comment éviter les interférences entre bornes voisines en 2,4 GHz ?
   <details><summary>Réponse</summary>

   En utilisant uniquement les canaux **1, 6 et 11**, en alternance, et en réglant la puissance pour limiter le recouvrement des cellules. Le contrôleur peut le faire automatiquement (RRM).

   </details>

[Solution complète](../tome-1-ccna/1.18-sans-fil/SOLUTION.md)

### 1.19 · [Virtualisation et conteneurs : VM, Docker et réseaux virtuels](../tome-1-ccna/1.19-virtualisation/)

1. Quelle est la différence entre un hyperviseur de type 1 et de type 2 ?
   <details><summary>Réponse</summary>

   Le **type 1** s'installe directement sur le matériel (ESXi, Proxmox, Hyper-V). Le **type 2** est une application sur un système existant (VirtualBox, Workstation).

   </details>
2. Quelle est la différence entre une VM et un conteneur ? Quand choisir l'un ou l'autre ?
   <details><summary>Réponse</summary>

   Une **VM** virtualise une machine complète avec son propre noyau : isolation forte, n'importe quel système. Un **conteneur** isole des processus sur le noyau de l'hôte : léger, rapide, idéal pour déployer des applications. Les deux se combinent souvent : des conteneurs dans des VM.

   </details>
3. Qu'est-ce qu'un commutateur virtuel ? Citez-en un.
   <details><summary>Réponse</summary>

   Un switch logiciel qui relie les cartes réseau virtuelles des VM entre elles et au réseau physique : vSwitch et vDS de VMware, pont Linux, Open vSwitch.

   </details>
4. Comment un service dans un conteneur est-il rendu joignable depuis le réseau ?
   <details><summary>Réponse</summary>

   En **publiant un port** : l'hôte traduit son adresse et son port vers ceux du conteneur (DNAT), comme une redirection de port sur un routeur. En production, un répartiteur de charge ou un *ingress* Kubernetes joue ce rôle.

   </details>
5. Qu'est-ce qu'un espace de noms réseau sous Linux ?
   <details><summary>Réponse</summary>

   Une instance séparée de la pile réseau du noyau : interfaces, adresses, routes, règles de pare-feu et sockets propres.

   </details>
6. Quelles conséquences la virtualisation a-t-elle pour l'équipe réseau (trafic est-ouest, VLAN jusqu'aux serveurs, mobilité des VM) ?
   <details><summary>Réponse</summary>

   Beaucoup de trafic entre serveurs dans le même datacenter (**est-ouest**), des **trunks** jusqu'aux hyperviseurs, et des VM qui se déplacent d'un serveur à l'autre en gardant leur adresse : il faut le même VLAN partout, ou une superposition comme VXLAN (Tome 3).

   </details>

[Solution complète](../tome-1-ccna/1.19-virtualisation/SOLUTION.md)

### 1.20 · [Gestion du réseau : JSON, API REST et Ansible](../tome-1-ccna/1.20-automatisation/)

1. Quelle est la différence entre le plan de contrôle et le plan de données ?
   <details><summary>Réponse</summary>

   Le **plan de contrôle** construit les décisions (protocoles de routage, STP, ARP). Le **plan de données** les applique à chaque paquet, souvent en matériel.

   </details>
2. Qu'est-ce qu'une API REST ? Quels formats de données utilise-t-elle ?
   <details><summary>Réponse</summary>

   Une interface de programmation qui expose des ressources par des URL et des verbes HTTP, sans état entre deux requêtes. Les données sont en **JSON** (le plus souvent) ou en XML.

   </details>
3. Que signifie « Ansible est idempotent » ? Pourquoi est-ce important ?
   <details><summary>Réponse</summary>

   Appliquer plusieurs fois le même playbook donne le même résultat qu'une seule fois : seules les différences sont appliquées. On peut le relancer sans risque, et il détecte les écarts de configuration.

   </details>
4. Ansible a-t-il besoin d'un agent sur les équipements réseau ? Comment s'y connecte-t-il ?
   <details><summary>Réponse</summary>

   **Non**. Il se connecte en SSH (ou par API : NETCONF, RESTCONF) depuis un poste de contrôle. C'est un modèle **push**, sans agent, contrairement à Puppet ou Chef.

   </details>
5. Quelle est la différence entre RESTCONF et NETCONF ?
   <details><summary>Réponse</summary>

   Les deux utilisent des modèles **YANG**. **NETCONF** fonctionne sur SSH (port 830), en XML, avec des transactions et plusieurs banques de configuration (*candidate*, *running*). **RESTCONF** fonctionne sur HTTPS, en JSON ou XML, avec les verbes REST : plus simple à utiliser depuis un script.

   </details>
6. Quels sont les risques de l'automatisation, et comment les limiter ?
   <details><summary>Réponse</summary>

   Une erreur se propage instantanément à **tout le parc**. Pour limiter le risque : tests en lab, mode vérification et diff, déploiement progressif (un équipement, puis un groupe), revue des modifications sous Git, et sauvegardes avant chaque exécution.

   </details>

[Solution complète](../tome-1-ccna/1.20-automatisation/SOLUTION.md)

### 1.21 · [L'IA au service de l'ingénieur réseau : utiliser, vérifier, protéger](../tome-1-ccna/1.21-ia-ingenieur-reseau/)

1. Quelle est la différence entre l'apprentissage automatique et l'IA générative ?
   <details><summary>Réponse</summary>

   L'**apprentissage automatique** apprend à partir de données pour prédire, classer ou détecter (anomalies, prévisions). L'**IA générative** produit du contenu nouveau (texte, code) à partir d'une demande.

   </details>
2. Donnez deux exemples concrets d'usage de l'IA dans l'exploitation d'un réseau.
   <details><summary>Réponse</summary>

   Détection d'anomalies dans le trafic ou la télémétrie, prévision de capacité, corrélation d'alarmes pour trouver la cause d'un incident, assistant qui résume des journaux ou propose un premier jet de configuration.

   </details>
3. Un assistant IA vous propose une configuration : que faites-vous avant de l'appliquer ?
   <details><summary>Réponse</summary>

   Je la **relis** (syntaxe, conformité à la demande, sécurité, effets de bord), je la **teste en lab**, je prépare la vérification et le retour arrière, puis je l'applique comme n'importe quelle modification, dans une fenêtre de changement.

   </details>
4. Qu'est-ce qu'une hallucination ? Comment s'en protéger ?
   <details><summary>Réponse</summary>

   Une réponse fausse mais plausible et affirmée. On s'en protège en vérifiant chaque commande (documentation officielle, aide contextuelle `?`, lab), en fournissant du contexte et en exigeant des vérifications.

   </details>
5. Quelles données ne doit-on jamais envoyer à un assistant IA public ?
   <details><summary>Réponse</summary>

   Secrets (mots de passe, clés, communautés), configurations complètes non anonymisées, données personnelles, informations sur les clients, et tout ce que la politique de l'entreprise classe comme confidentiel.

   </details>
6. L'IA va-t-elle remplacer les ingénieurs réseau ?
   <details><summary>Réponse</summary>

   L'IA automatise une partie du travail (premiers jets, recherche, synthèse). Elle augmente la valeur de ce qui reste humain : comprendre le besoin, concevoir, vérifier, décider et assumer la responsabilité d'un changement. Un ingénieur qui sait se servir de l'IA **et** la contrôler remplacera celui qui ne sait faire ni l'un ni l'autre.

   </details>

[Solution complète](../tome-1-ccna/1.21-ia-ingenieur-reseau/SOLUTION.md)

### 1.22 · [Dépannage des interfaces et de la couche 2](../tome-1-ccna/1.22-depannage-l2/)

1. Décrivez votre méthode de dépannage quand un utilisateur n'a « plus de réseau ».
   <details><summary>Réponse</summary>

   Je reproduis le symptôme, je délimite le périmètre (un poste, un VLAN, un étage, tout le site), puis je remonte les couches : lien physique et état du port, VLAN et trunks, adressage et passerelle, routage, services (DNS, DHCP). Une seule modification à la fois, chacune vérifiée, et tout est noté.

   </details>
2. Qu'est-ce qu'un port err-disabled ? Citez trois causes.
   <details><summary>Réponse</summary>

   Un port que le switch a désactivé à cause d'une erreur. Causes : violation de **port-security**, **BPDU Guard**, *flapping* du lien, **UDLD**, dépassement de débit **DHCP snooping**, négociation EtherChannel incohérente. On le réactive par `shutdown` / `no shutdown`, ou avec `errdisable recovery`.

   </details>
3. Que se passe-t-il quand le VLAN natif diffère aux deux extrémités d'un trunk ?
   <details><summary>Réponse</summary>

   Les trames non étiquetées passent d'un VLAN à l'autre (fuite entre VLAN). CDP le signale, Spanning Tree bloque le port pour ces VLAN. C'est aussi une faille de sécurité (saut de VLAN).

   </details>
4. Un lien montre des collisions tardives : quelle est la cause probable ?
   <details><summary>Réponse</summary>

   Un **désaccord de duplex** : le côté en half-duplex voit des collisions tardives, le côté en full-duplex des erreurs CRC et des *runts*.

   </details>
5. Quelle distance maximale pour du cuivre en Ethernet ? Et pour de la fibre multimode et monomode ?
   <details><summary>Réponse</summary>

   **100 m** en cuivre (Ethernet sur paires torsadées). Fibre **multimode** : de quelques centaines de mètres (10 Gbit/s) à 2 km (100 Mbit/s). **Monomode** : de 10 km à plus de 80 km selon les modules.

   </details>
6. Qu'est-ce que l'auto-MDIX ?
   <details><summary>Réponse</summary>

   La détection automatique du type de câble (droit ou croisé), qui inverse les paires d'émission et de réception si nécessaire.

   </details>

[Solution complète](../tome-1-ccna/1.22-depannage-l2/SOLUTION.md)

### 1.23 · [Tickets de dépannage CCNA](../tome-1-ccna/1.23-tickets-ccna/)

1. Un utilisateur a une adresse en `169.254.x.x`. Qu'en déduisez-vous ?
   <details><summary>Réponse</summary>

   Le poste n'a reçu **aucune réponse DHCP** et s'est attribué une adresse APIPA. Pistes : port ou VLAN du poste, relais DHCP (`ip helper-address`), joignabilité du serveur, pool épuisé, DHCP snooping.

   </details>
2. Les sites répondent par leur adresse IP, mais pas par leur nom. Quelles sont les causes possibles ?
   <details><summary>Réponse</summary>

   Mauvais serveur DNS reçu par DHCP, serveur DNS injoignable, **filtrage du port 53** (UDP, et TCP pour les grandes réponses), nom absent ou mal écrit dans la zone, cache périmé.

   </details>
3. Deux routeurs OSPF ne deviennent pas voisins. Quels paramètres doivent être identiques ?
   <details><summary>Réponse</summary>

   Même **sous-réseau** et même masque, même **zone**, mêmes intervalles **hello** et **dead**, même **type d'authentification** et même clé, même **MTU** (sinon blocage en *ExStart*), même type de zone (stub…), et des router-ID différents.

   </details>
4. Pourquoi un switch de niveau 2 a-t-il besoin d'une passerelle par défaut ?
   <details><summary>Réponse</summary>

   Pour **répondre** aux équipements d'autres réseaux qui l'administrent, l'interrogent en SNMP ou reçoivent ses journaux. Sans elle, il n'est joignable que depuis son propre sous-réseau.

   </details>
5. Comment vérifier qu'une règle de NAT est utilisée ?
   <details><summary>Réponse</summary>

   `show ip nat translations` pendant un flux, `show ip nat statistics` (compteurs *hits* et *misses*), et les compteurs de l'ACL de NAT (`show access-lists`).

   </details>
6. Comment prouvez-vous qu'un ticket est résolu ?
   <details><summary>Réponse</summary>

   Je **reproduis le test du symptôme** décrit par l'utilisateur et il fonctionne, je vérifie que les services voisins fonctionnent toujours, je documente la cause et la correction, et je fais **confirmer** par l'utilisateur avant de clore.

   </details>

[Solution complète](../tome-1-ccna/1.23-tickets-ccna/SOLUTION.md)

### 1.25 · [Réflexes de dépannage : dix mini-pannes en cinq minutes](../tome-1-ccna/1.25-reflexes-depannage/)

1. Un utilisateur dit « je n'ai plus de réseau ». Quelles sont les trois premières questions que vous lui posez, et pourquoi ?
   <details><summary>Réponse</summary>

   *Depuis quand ? Qu'est-ce qui marche encore ? Êtes-vous le seul ?* La première situe un changement, la deuxième isole la couche (adresse ? passerelle ? interne ? externe ?), la troisième donne le périmètre (poste, VLAN, site). Trois réponses, et l'on sait déjà où regarder.

   </details>
2. Comment distinguez-vous en une commande un problème de routage d'un problème de NAT sur un routeur de bordure ?
   <details><summary>Réponse</summary>

   `show ip nat translations` pendant un test : des entrées apparaissent, le NAT traduit ; aucune entrée alors que `show ip route` connaît la destination et que le routeur lui-même sort, le NAT ne voit pas le trafic (interface `inside`/`outside` manquante, ACL de la règle). `show ip nat statistics` résume tout en un écran.

   </details>
3. Le ping échoue mais le web fonctionne : que concluez-vous, et que répondez-vous à celui qui dit « c'est le réseau » ?
   <details><summary>Réponse</summary>

   Le chemin aller-retour fonctionne pour le TCP ; seul l'ICMP est filtré quelque part (ACL de retour sans `echo-reply`, pare-feu, politique du serveur distant). Ce n'est pas une panne, et le ping n'est pas un test de service. Réponse : « le réseau achemine ; voici la règle qui bloque le ping, voulez-vous que je l'ouvre ? »

   </details>
4. Pourquoi une panne de relais DHCP n'est-elle visible qu'au bout de plusieurs heures, voire de plusieurs jours ?
   <details><summary>Réponse</summary>

   Les postes gardent leur bail (souvent 8 jours, renouvelé à la moitié) et ne redemandent rien : la panne ne touche que les renouvellements qui échouent et les nouveaux arrivants. Elle apparaît le lundi matin, après les redémarrages du week-end.

   </details>
5. Quelle différence de symptôme entre une SVI éteinte et un VLAN retiré d'un trunk ?
   <details><summary>Réponse</summary>

   SVI éteinte : les postes ont une adresse (bail existant) et pingent entre eux dans le VLAN, mais pas la passerelle ni au-delà ; le trunk porte toujours le VLAN. VLAN retiré du trunk : les postes du switch d'accès ne joignent plus rien hors de leur switch, pas même la passerelle, et le DHCP échoue aussi ; les postes du même VLAN sur le switch de distribution fonctionnent.

   </details>
6. Que notez-vous dans le ticket une fois la panne corrigée, et pourquoi la « première commande passée » y a-t-elle sa place ?
   <details><summary>Réponse</summary>

   Cause réelle (pas « redémarré »), modification faite, test de preuve et son résultat, durée, et la première commande passée : relue à froid, elle dit si le diagnostic a été direct ou hésitant, et c'est elle que l'équipe réutilisera dans sa checklist de premier niveau.

   </details>

[Solution complète](../tome-1-ccna/1.25-reflexes-depannage/SOLUTION.md)

### 1.26 · [Principes du sans-fil : RF, trames 802.11, sécurité WPA2/WPA3 et plan de canaux](../tome-1-ccna/1.26-principes-sans-fil/)

1. Pourquoi n'utilise-t-on que les canaux 1, 6 et 11 en 2,4 GHz, et pourquoi le 5 GHz n'a-t-il pas ce problème ?
   <details><summary>Réponse</summary>

   En 2,4 GHz, les canaux sont espacés de 5 MHz mais une transmission occupe 20 MHz : deux canaux ne sont indépendants que s'ils sont séparés d'au moins cinq numéros, d'où 1, 6 et 11 (13 canaux en Europe, 1, 5, 9, 13 est aussi possible mais incompatible avec les voisins en 1/6/11). En 5 GHz, les canaux numérotés sont déjà espacés de 20 MHz : aucun chevauchement entre canaux adjacents.

   </details>
2. Un utilisateur a « cinq barres » et un débit catastrophique. Quelles causes envisagez-vous ?
   <details><summary>Réponse</summary>

   Les « barres » ne mesurent que la puissance reçue. Causes possibles : interférences (SNR faible malgré un bon RSSI : micro-ondes, Bluetooth, voisin sur le même canal), cellule saturée (trop de clients, temps d'antenne partagé), débits lents d'un client éloigné qui ralentissent toute la cellule, canal large sur une bande encombrée, trames de gestion à bas débit, ou tout simplement un problème en amont de la borne (uplink, DHCP, DNS, WAN).

   </details>
3. Décrivez ce qui se passe entre le moment où un portable voit un SSID et celui où il a une adresse IP.
   <details><summary>Réponse</summary>

   Balayage (balises reçues ou requêtes de sondage), choix d'une borne, authentification 802.11 ouverte (deux trames), association (requête et réponse, avec l'AID), authentification de sécurité (poignée de main EAPOL à quatre messages pour WPA2-PSK ; SAE puis EAPOL pour WPA3 ; 802.1X/EAP puis EAPOL en entreprise), puis le trafic de couche 3 habituel : DHCP (découverte, offre, requête, accusé), ARP de la passerelle, DNS.

   </details>
4. Quelle est la différence entre WPA2-PSK et WPA3-SAE pour l'utilisateur, et pour l'attaquant ?
   <details><summary>Réponse</summary>

   Pour l'utilisateur, rien ne change (un mot de passe). Pour l'attaquant, tout : en WPA2-PSK, une capture de la poignée de main permet une attaque par dictionnaire hors ligne ; en WPA3-SAE, chaque essai de mot de passe exige un échange en direct avec la borne, le secret de session est éphémère (*forward secrecy*) et les trames de gestion sont protégées.

   </details>
5. À quoi servent les trames de gestion protégées (802.11w), et quelle attaque empêchent-elles ?
   <details><summary>Réponse</summary>

   Elles authentifient et chiffrent les trames de gestion unicast (désauthentification, dissociation, action) et protègent les diffusions par un code d'intégrité : un attaquant ne peut plus déconnecter un client en forgeant une désauthentification, attaque qui sert au déni de service et à forcer une nouvelle poignée de main à capturer.

   </details>
6. Comment une borne pirate qui annonce votre SSID est-elle détectée, et que faites-vous ?
   <details><summary>Réponse</summary>

   Les bornes écoutent les autres canaux en arrière-plan et le contrôleur compare les BSSID entendus à ceux qu'il gère : un BSSID inconnu qui annonce un SSID de l'entreprise est classé pirate (*rogue*), localisé par triangulation des puissances reçues, et peut être confiné (désauthentification de ses clients, uniquement si l'on est sûr qu'il usurpe le réseau de l'entreprise). On vérifie ensuite s'il est branché sur le réseau filaire (détection par la MAC côté switch, ou par un test de connectivité) : c'est le cas grave, à débrancher sur-le-champ.

   </details>

[Solution complète](../tome-1-ccna/1.26-principes-sans-fil/SOLUTION.md)

## Tome 2 · CCNP Enterprise

### 2.01 · [Trunks et VTP : DTP, VTPv3 et VLAN étendus](../tome-2-ccnp/2.01-trunks-vtp/)

1. Que se passe-t-il entre deux ports en *dynamic auto* ? Et entre *trunk* et *access* ?
   <details><summary>Réponse</summary>

   **auto/auto** : le lien reste en accès. **trunk/access** : désaccord, le côté trunk étiquette des trames que l'autre côté rejette. Seul le VLAN natif passe.

   </details>
2. Pourquoi désactiver DTP sur les liens entre switchs et sur les ports d'accès ?
   <details><summary>Réponse</summary>

   Pour un comportement **prévisible** (pas de trunk qui apparaît ou disparaît) et pour la **sécurité** : un attaquant qui négocie un trunk accède à tous les VLAN.

   </details>
3. Quelles sont les différences entre VTP v2 et v3 ?
   <details><summary>Réponse</summary>

   VTPv3 apporte le **serveur primaire** (protection contre les écrasements accidentels), le **mot de passe caché**, les **VLAN étendus**, la distribution de la configuration **MST** et des VLAN privés, et la possibilité de désactiver VTP par port.

   </details>
4. Qu'est-ce que la « bombe VTP », et comment l'éviter ?
   <details><summary>Réponse</summary>

   Un switch avec une révision plus élevée écrase la base VLAN du domaine (v1/v2). On l'évite avec VTPv3, ou en remettant la révision à zéro avant tout raccordement, ou en mode transparent.

   </details>
5. Pourquoi un switch transparent doit-il quand même créer certains VLAN ?
   <details><summary>Réponse</summary>

   Parce qu'il **transporte** des trames de ces VLAN : il ne peut commuter que dans des VLAN de sa propre base.

   </details>
6. À quoi sert l'élagage VTP ? Quels VLAN ne peuvent pas être élagués ?
   <details><summary>Réponse</summary>

   À ne pas envoyer la diffusion et les trames inconnues d'un VLAN vers un switch qui n'a aucun port dans ce VLAN. Le VLAN 1 et les VLAN réservés ne sont jamais élagués.

   </details>

[Solution complète](../tome-2-ccnp/2.01-trunks-vtp/SOLUTION.md)

### 2.02 · [MST : région, instances et interopérabilité avec Rapid PVST+](../tome-2-ccnp/2.02-mst/)

1. Pourquoi passer de Rapid PVST+ à MST ? Quels inconvénients ?
   <details><summary>Réponse</summary>

   MST regroupe les VLAN dans quelques instances : moins de calcul, un seul BPDU par lien, une convergence rapide (fondée sur RSTP) et un standard IEEE. Inconvénients : la configuration de la région doit être strictement identique partout, et toute modification de la table de correspondance déclenche une reconvergence.

   </details>
2. Quelles sont les trois conditions pour que deux switchs soient dans la même région MST ?
   <details><summary>Réponse</summary>

   Même **nom**, même **révision**, même **table** de correspondance entre VLAN et instances.

   </details>
3. Quelle différence entre IST, CIST et MSTI ?
   <details><summary>Réponse</summary>

   L'**IST** (instance 0) est l'arbre interne d'une région. Le **CIST** est l'arbre commun qui relie les régions entre elles et avec les domaines STP, RSTP et PVST+ : l'IST en est la partie interne à une région. Les **MSTI** (1 à 4094 selon les plateformes) sont les instances supplémentaires, internes à une région.

   </details>
4. Que se passe-t-il sur un port de frontière pour les instances autres que 0 ?
   <details><summary>Réponse</summary>

   Elles prennent le même rôle et le même état que l'instance 0 sur ce port : on ne peut pas faire de partage de charge par instance à travers une frontière.

   </details>
5. Qu'est-ce qu'une incohérence de simulation PVST, et comment la corriger ?
   <details><summary>Réponse</summary>

   Un BPDU PVST+ reçu sur un port de frontière contredit la règle de cohérence : par exemple, un VLAN qui annonce une meilleure racine que le CIST alors que la racine est dans la région. Le port est bloqué (`PVST_Inc`). On corrige les priorités côté PVST+, ou on migre le switch en MST.

   </details>
6. Pourquoi faut-il modifier la table de correspondance MST le même jour sur tous les switchs ?
   <details><summary>Réponse</summary>

   Parce qu'un switch dont la table diffère sort de la région. Il devient un port de frontière pour ses voisins, avec perte du partage de charge, voire des chemins sous-optimaux, jusqu'à ce que tous les switchs aient la même table.

   </details>

[Solution complète](../tome-2-ccnp/2.02-mst/SOLUTION.md)

### 2.03 · [Spanning tree : optimisation, protections et dépannage](../tome-2-ccnp/2.03-protections-stp/)

1. Que fait PortFast, et pourquoi ne faut-il jamais l'activer sur un port vers un switch ?
   <details><summary>Réponse</summary>

   Le port passe directement en *forwarding* et ne génère pas de notification de changement de topologie (TCN) à chaque montée. Vers un switch, il risquerait d'ouvrir une boucle avant que le spanning tree n'ait convergé.

   </details>
2. Différence entre BPDU Guard et Root Guard ? Où place-t-on chacun ?
   <details><summary>Réponse</summary>

   **BPDU Guard** éteint (*err-disabled*) un port PortFast qui reçoit **n'importe quel** BPDU : on le met sur les ports de postes. **Root Guard** bloque un port qui reçoit un BPDU **supérieur** et le relâche ensuite tout seul : on le met sur les ports de distribution qui descendent vers l'accès.

   </details>
3. Contre quelle panne Loop Guard protège-t-il ? Et UDLD ?
   <details><summary>Réponse</summary>

   Loop Guard protège contre la **disparition des BPDU** sur un port racine ou *alternate* : lien unidirectionnel, équipement bloqué. UDLD détecte le lien unidirectionnel au niveau physique, par échange de messages en écho, et éteint le port.

   </details>
4. Pourquoi BPDU Filter configuré sur une interface est-il dangereux ?
   <details><summary>Réponse</summary>

   Parce que le port ignore tout BPDU reçu : une boucle derrière ce port est invisible pour le spanning tree.

   </details>
5. Un port est en *err-disabled* : comment trouves-tu la cause, et comment le relances-tu ?
   <details><summary>Réponse</summary>

   `show interfaces status err-disabled` et les journaux (`%PM-4-ERR_DISABLE`) donnent la cause. On supprime la cause, puis `shutdown` et `no shutdown`, ou bien on attend `errdisable recovery`.

   </details>
6. Pourquoi le lien entre deux switchs de distribution doit-il être doublé ?
   <details><summary>Réponse</summary>

   Pour que la distribution de secours garde un chemin direct vers la racine. Sinon, son chemin passe par l'accès (Root Guard le bloque) ou par des liens d'accès non dimensionnés pour cela.

   </details>

[Solution complète](../tome-2-ccnp/2.03-protections-stp/SOLUTION.md)

### 2.04 · [Campus : HSRP avec suivi IP SLA, VRRPv3 et GLBP](../tome-2-ccnp/2.04-campus-fhrp/)

1. Compare HSRP, VRRP et GLBP : standard, rôles, adresses MAC virtuelles, partage de charge.
   <details><summary>Réponse</summary>

   **HSRP** : Cisco, un actif et un en attente, MAC `0000.0c9f.fXXX` (v2), pas de préemption par défaut. **VRRP** : standard IETF (RFC 5798 pour v3), un maître et des secours, MAC `0000.5e00.01XX`, préemption par défaut, et l'adresse virtuelle peut être celle d'une interface réelle. **GLBP** : Cisco, un AVG et jusqu'à 4 AVF qui transmettent tous, MAC `0007.b400.XXYY`, partage de charge intégré.

   </details>
2. Pourquoi la préemption n'est-elle pas active par défaut en HSRP ? Pourquoi un délai ?
   <details><summary>Réponse</summary>

   Pour qu'un routeur qui redémarre ne reprenne pas le trafic sans y avoir été autorisé. Le délai lui laisse le temps de construire ses tables de routage et ARP avant de devenir actif.

   </details>
3. À quoi sert IP SLA dans une architecture de campus ?
   <details><summary>Réponse</summary>

   À mesurer un chemin de bout en bout (ping, latence, gigue, HTTP) et à alimenter des objets de suivi : bascule de passerelle, route statique conditionnelle, déclenchement de PBR.

   </details>
4. Pourquoi aligner la racine spanning tree sur la passerelle active ?
   <details><summary>Réponse</summary>

   Pour que le trafic des postes atteigne la passerelle par le chemin le plus court, sans traverser l'autre distribution, et que la panne d'un lien affecte de façon cohérente les deux mécanismes.

   </details>
5. Dans quelle topologie GLBP a-t-il un vrai intérêt ?
   <details><summary>Réponse</summary>

   Quand plusieurs passerelles sont joignables **en parallèle** depuis l'accès : liens montants tous actifs (topologie sans boucle, VSS, StackWise Virtual, ou VLAN limité à un seul switch d'accès).

   </details>
6. Comment répartir la charge avec HSRP ou VRRP, qui n'ont qu'un routeur actif par groupe ?
   <details><summary>Réponse</summary>

   En configurant **plusieurs groupes** : un groupe par VLAN avec des actifs différents (ce que fait ce lab avec HSRP et VRRP), ou deux groupes sur le même VLAN avec deux adresses virtuelles distribuées à des moitiés de postes par DHCP.

   </details>

[Solution complète](../tome-2-ccnp/2.04-campus-fhrp/SOLUTION.md)

### 2.05 · [OSPF multizone : rôles des routeurs et types de LSA](../tome-2-ccnp/2.05-ospf-multizone/)

1. Quels sont les types de LSA 1 à 5, qui les génère et quelle est leur portée ?
   <details><summary>Réponse</summary>

   **Type 1** (Router) : chaque routeur, portée zone. **Type 2** (Network) : le DR d'un segment multiaccès, portée zone. **Type 3** (Summary) : l'ABR, préfixes d'autres zones. **Type 4** (ASBR Summary) : l'ABR, pour joindre un ASBR d'une autre zone. **Type 5** (External) : l'ASBR, portée domaine sauf zones *stub* et NSSA.

   </details>
2. Pourquoi l'élection du DR n'est-elle pas préemptive ? Comment empêcher un routeur de devenir DR ?
   <details><summary>Réponse</summary>

   Pour ne pas perturber un segment stable : chaque changement de DR force la resynchronisation des adjacences. Priorité 0 : jamais DR ni BDR.

   </details>
3. Différence entre E1 et E2 ? Lequel choisir quand il y a plusieurs ASBR ?
   <details><summary>Réponse</summary>

   **E2** (défaut) : métrique externe seule, identique partout. **E1** : externe + coût interne. Avec plusieurs ASBR qui annoncent les mêmes préfixes, E1 fait sortir chaque routeur par l'ASBR le plus proche.

   </details>
4. À quoi sert un LSA de type 4 ?
   <details><summary>Réponse</summary>

   À indiquer aux routeurs d'une zone comment joindre un ASBR situé dans une autre zone, pour qu'ils puissent utiliser ses LSA de type 5.

   </details>
5. Pourquoi toutes les zones doivent-elles toucher la zone 0 ?
   <details><summary>Réponse</summary>

   Parce que le routage entre zones est de type vecteur de distance : sans passage obligé par la zone 0, des boucles seraient possibles. Les ABR n'acceptent les LSA de type 3 que reçus de la zone 0.

   </details>
6. Pourquoi régler la même bande passante de référence sur tous les routeurs ?
   <details><summary>Réponse</summary>

   Pour que les coûts soient cohérents : chaque routeur calcule le coût de **ses** liens. Avec des références différentes, les chemins choisis deviennent incohérents et asymétriques.

   </details>

[Solution complète](../tome-2-ccnp/2.05-ospf-multizone/SOLUTION.md)

### 2.06 · [OSPF : zones stub, totally stubby, NSSA et résumés](../tome-2-ccnp/2.06-ospf-zones-speciales/)

1. Quelles différences entre *stub*, *totally stubby*, NSSA et *totally NSSA* ?
   <details><summary>Réponse</summary>

   **Stub** : pas de type 5 (ni de type 4), un défaut de type 3. **Totally stubby** : en plus, pas de type 3, sauf le défaut. **NSSA** : comme *stub*, mais un ASBR interne peut injecter des routes en type 7 ; pas de défaut automatique. **Totally NSSA** : NSSA sans type 3, avec un défaut de type 3.

   </details>
2. Pourquoi une zone *stub* ne peut-elle pas contenir d'ASBR ni de lien virtuel ?
   <details><summary>Réponse</summary>

   Un ASBR génère des LSA de type 5, interdits dans une zone *stub*. Un lien virtuel doit traverser une zone de transit qui peut porter toute la base : une zone *stub* ne le peut pas.

   </details>
3. Qu'est-ce qu'un LSA de type 7 ? Qui le traduit, et en quoi ?
   <details><summary>Réponse</summary>

   Un LSA externe propre aux NSSA. L'ABR de la NSSA (le traducteur élu s'il y en a plusieurs) le traduit en type 5 pour le reste du domaine, si le bit P est positionné.

   </details>
4. Pourquoi un résumé crée-t-il une route vers `Null0` sur le routeur qui le génère ?
   <details><summary>Réponse</summary>

   Pour éviter les boucles de routage : un paquet pour une partie inexistante du résumé est détruit sur place au lieu de suivre une route par défaut qui le renverrait.

   </details>
5. Différence entre `area range` et `summary-address` ?
   <details><summary>Réponse</summary>

   `area range` résume les routes **interzones**, sur un ABR. `summary-address` résume les routes **externes**, sur un ASBR ou sur un ABR traducteur de NSSA.

   </details>
6. Quel risque présente un résumé quand l'un des sous-réseaux tombe ?
   <details><summary>Réponse</summary>

   Le résumé reste annoncé : le trafic vers le sous-réseau tombé est attiré jusqu'au routeur qui résume, où il est détruit. Avec deux ABR qui résument, le trafic peut aussi aller vers celui qui n'a plus le sous-réseau.

   </details>

[Solution complète](../tome-2-ccnp/2.06-ospf-zones-speciales/SOLUTION.md)

### 2.07 · [OSPF : lien virtuel, authentification et filtrage](../tome-2-ccnp/2.07-ospf-securite-filtrage/)

1. Dans quels cas utilise-t-on un lien virtuel ? Quelles restrictions sur la zone de transit ?
   <details><summary>Réponse</summary>

   Pour raccorder à la zone 0 une zone qui ne la touche pas, ou pour recoller une zone 0 coupée en deux, en général pendant une migration. La zone de transit ne peut pas être *stub* ni NSSA, et doit avoir une connectivité complète.

   </details>
2. Quelles méthodes d'authentification propose OSPFv2 ? Laquelle recommandes-tu, et pourquoi ?
   <details><summary>Réponse</summary>

   Aucune (type 0), en clair (type 1, à proscrire), MD5 (type 2), et HMAC-SHA (RFC 5709) par *key chain* sur IOS-XE. On recommande HMAC-SHA-256 : MD5 est cryptographiquement faible.

   </details>
3. Pourquoi l'authentification de la zone 0 casse-t-elle souvent les liens virtuels ?
   <details><summary>Réponse</summary>

   Parce que le lien virtuel appartient à la zone 0 : l'authentification de la zone s'applique à lui, et il faut configurer la même méthode et une clé aux deux extrémités.

   </details>
4. Différence entre `area filter-list`, `distribute-list in` et `area range … not-advertise` ?
   <details><summary>Réponse</summary>

   `area filter-list` empêche un ABR de générer des LSA de type 3 (effet sur toute une zone). `distribute-list in` empêche l'installation de routes sur **un** routeur (la base est inchangée). `area range … not-advertise` supprime les préfixes contenus dans une plage, sur un ABR.

   </details>
5. Pourquoi un `distribute-list in` mal placé peut-il créer un trou noir ?
   <details><summary>Réponse</summary>

   Parce que les autres routeurs continuent à calculer des chemins qui passent par ce routeur, qui n'a pas la route.

   </details>
6. Comment changer une clé d'authentification OSPF sans coupure ?
   <details><summary>Réponse</summary>

   Avec une *key chain* et plusieurs clés : on ajoute la nouvelle clé partout (les routeurs envoient alors avec la plus récente et acceptent les deux), on vérifie, puis on retire l'ancienne. En MD5 classique, IOS gère aussi plusieurs `message-digest-key` en parallèle (*rollover*).

   </details>

[Solution complète](../tome-2-ccnp/2.07-ospf-securite-filtrage/SOLUTION.md)

### 2.08 · [OSPFv3 avec familles d'adresses (IPv4 et IPv6)](../tome-2-ccnp/2.08-ospfv3-af/)

1. Quelles différences entre OSPFv2 et OSPFv3 ?
   <details><summary>Réponse</summary>

   OSPFv3 fonctionne par lien et non par sous-réseau, dialogue sur les adresses *link-local*, sépare la topologie des préfixes (nouveaux LSA de types 8 et 9), n'a plus d'authentification intégrée (IPsec ou remorque RFC 7166), et sait porter plusieurs familles d'adresses avec des instances.

   </details>
2. Pourquoi OSPFv3 utilise-t-il les adresses *link-local* ?
   <details><summary>Réponse</summary>

   Parce qu'elles existent toujours, sur chaque interface IPv6, indépendamment de l'adressage global, et qu'elles sont uniques sur le lien : le routage ne dépend pas de la numérotation des liens.

   </details>
3. Comment OSPFv3 transporte-t-il IPv4, et que faut-il sur l'interface ?
   <details><summary>Réponse</summary>

   Par une instance dédiée (64 à 95) dont les paquets restent des paquets IPv6. Il faut IPv6 actif sur l'interface (`ipv6 enable` suffit) et une adresse IPv4 pour les préfixes à annoncer.

   </details>
4. Que sont les LSA de types 8 et 9 ?
   <details><summary>Réponse</summary>

   Type 8 (*Link*) : portée lien, annonce l'adresse *link-local* et les préfixes du lien aux voisins. Type 9 (*Intra-Area-Prefix*) : portée zone, annonce les préfixes d'un routeur ou d'un réseau de transit.

   </details>
5. Comment migrer d'OSPFv2 vers OSPFv3 sans coupure ?
   <details><summary>Réponse</summary>

   Faire tourner les deux protocoles en parallèle, avec une distance administrative plus faible pour le nouveau, vérifier que toutes les routes viennent du nouveau, supprimer l'ancien, puis rétablir la distance par défaut.

   </details>
6. Comment OSPFv3 est-il authentifié ?
   <details><summary>Réponse</summary>

   Par IPsec (AH ou ESP) configuré par interface ou par zone, ou, sur les versions récentes, par la remorque d'authentification de la RFC 7166 (HMAC-SHA avec *key chain*).

   </details>

[Solution complète](../tome-2-ccnp/2.08-ospfv3-af/SOLUTION.md)

### 2.09 · [EIGRP classique puis nommé : DUAL, partage inégal, stub et résumés](../tome-2-ccnp/2.09-eigrp/)

1. Explique FD, RD, successeur, successeur faisable et condition de faisabilité.
   <details><summary>Réponse</summary>

   **FD** : meilleure métrique connue vers la destination depuis le dernier passage en état passif. **RD** : métrique annoncée par un voisin (sa propre distance). **Successeur** : voisin du meilleur chemin. **Successeur faisable** : voisin dont la RD est strictement inférieure à la FD ; il garantit l'absence de boucle et sert de secours immédiat.

   </details>
2. Que se passe-t-il quand le successeur disparaît et qu'il n'y a pas de successeur faisable ?
   <details><summary>Réponse</summary>

   La route passe en état actif. Le routeur interroge tous ses voisins et attend toutes les réponses avant de recalculer. En l'absence de réponse, la route devient SIA.

   </details>
3. Pourquoi EIGRP est-il le seul IGP à savoir partager la charge sur des coûts inégaux ?
   <details><summary>Réponse</summary>

   Grâce à la condition de faisabilité : un successeur faisable ne peut pas créer de boucle, même avec une métrique plus élevée. OSPF ne dispose d'aucune garantie équivalente pour un chemin plus coûteux.

   </details>
4. À quoi sert un routeur *stub* ? Quels types de routes peut-il annoncer ?
   <details><summary>Réponse</summary>

   À ne jamais recevoir de requêtes et à ne pas servir de transit. Il peut annoncer ses réseaux connectés, ses résumés, ses routes statiques, ses routes redistribuées, ou seulement une liste filtrée (*leak-map*) ; ou rien du tout (*receive-only*).

   </details>
5. Quels avantages apporte le mode nommé ?
   <details><summary>Réponse</summary>

   Toute la configuration au même endroit, les métriques larges (adaptées aux liens au-delà de 1 Gb/s), l'authentification HMAC-SHA-256, IPv4 et IPv6 dans un même processus, et la possibilité de VRF par famille d'adresses.

   </details>
6. Quels paramètres doivent concorder pour que deux routeurs EIGRP deviennent voisins ?
   <details><summary>Réponse</summary>

   Le numéro de système autonome, les coefficients K, le même sous-réseau primaire sur l'interface, l'authentification. Les minuteries *hello* et *hold* peuvent différer (contrairement à OSPF).

   </details>

[Solution complète](../tome-2-ccnp/2.09-eigrp/SOLUTION.md)

### 2.10 · [Redistribution mutuelle et contrôle des routes](../tome-2-ccnp/2.10-redistribution/)

1. Pourquoi faut-il une métrique d'amorçage en EIGRP, et pas en OSPF ?
   <details><summary>Réponse</summary>

   EIGRP calcule sa métrique à partir de la bande passante et du délai, qu'il ne peut pas déduire d'une autre métrique. OSPF attribue une métrique par défaut (20, type E2) aux routes redistribuées.

   </details>
2. Qu'est-ce qu'un retour de route (*route feedback*) ? Comment l'empêcher ?
   <details><summary>Réponse</summary>

   Une route redistribuée d'un domaine A vers B, puis réinjectée de B vers A par un autre point de redistribution. On l'empêche avec des étiquettes et des *route maps* qui refusent les routes déjà marquées, ou avec des listes de préfixes.

   </details>
3. Pourquoi la redistribution en deux points crée-t-elle des chemins sous-optimaux ?
   <details><summary>Réponse</summary>

   Parce que la distance administrative compare des protocoles, pas des chemins : une route externe EIGRP (170) perd contre sa propre copie revenue par OSPF (110), même si le chemin est plus long.

   </details>
4. Comparer marquage, filtrage et réglage de distance pour sécuriser une redistribution.
   <details><summary>Réponse</summary>

   Le **marquage** est automatique et suit les routes, mais il faut que tous les protocoles le transportent (c'est le cas d'EIGRP et d'OSPF). Le **filtrage** par préfixe est précis mais à maintenir. Le **réglage de distance** agit sur le choix du chemin, globalement ou par préfixe, mais il est facile de déplacer le problème.

   </details>
5. Pourquoi un résumé externe peut-il créer une boucle entre deux ASBR ?
   <details><summary>Réponse</summary>

   Chaque ASBR installe une route de rejet de distance 254 pour son résumé, qui perd contre le résumé (distance 110) annoncé par l'autre ASBR. Les paquets vers une partie inexistante de la plage tournent entre les deux.

   </details>
6. Que fait `distribute-list in` en OSPF, et que ne fait-il pas ?
   <details><summary>Réponse</summary>

   Il empêche l'installation de routes OSPF dans la table de routage du routeur. Il ne filtre pas les LSA : la base OSPF et les autres routeurs ne sont pas touchés.

   </details>

[Solution complète](../tome-2-ccnp/2.10-redistribution/SOLUTION.md)

### 2.11 · [Deux opérateurs : IP SLA, routes suivies, NAT par route map et PBR](../tome-2-ccnp/2.11-pbr-ipsla/)

1. Comment détecter la panne d'un opérateur quand le lien local reste *up* ?
   <details><summary>Réponse</summary>

   Avec une sonde de bout en bout (IP SLA) vers une cible située au-delà de l'opérateur, épinglée sur cet opérateur, et un objet de suivi qui pilote la route.

   </details>
2. Qu'est-ce qu'une route statique flottante ?
   <details><summary>Réponse</summary>

   Une route statique avec une distance administrative plus élevée que la route principale : elle n'est installée que si la principale disparaît.

   </details>
3. Pourquoi faut-il un NAT par *route map* avec deux opérateurs ?
   <details><summary>Réponse</summary>

   Parce qu'il faut traduire vers l'adresse de l'opérateur **de sortie** : avec une seule règle liée à une interface, le trafic qui sort par l'autre opérateur n'est pas traduit, ou l'est avec la mauvaise adresse.

   </details>
4. À quoi sert PBR ? Quelles sont ses limites ?
   <details><summary>Réponse</summary>

   À choisir le chemin selon d'autres critères que la destination : source, application, marquage. Limites : configuration statique, difficile à faire évoluer et à dépanner ; seulement sur le trafic entrant (sauf politique locale) ; sur les plateformes modestes, traitement parfois plus coûteux.

   </details>
5. Que fait `verify-availability` ?
   <details><summary>Réponse</summary>

   Elle conditionne l'utilisation d'un prochain saut à l'état d'un objet de suivi, avec repli sur le saut suivant ou sur le routage normal.

   </details>
6. Pourquoi faut-il des délais sur un objet de suivi ?
   <details><summary>Réponse</summary>

   Pour éviter qu'une perte de quelques paquets ne fasse basculer le trafic, et qu'un lien instable ne provoque des oscillations en rafale.

   </details>

[Solution complète](../tome-2-ccnp/2.11-pbr-ipsla/SOLUTION.md)

### 2.12 · [VRF-Lite : tables de routage séparées et fuite de routes](../tome-2-ccnp/2.12-vrf-lite/)

1. Qu'est-ce qu'une VRF ? Qu'est-ce que VRF-Lite par rapport à MPLS L3VPN ?
   <details><summary>Réponse</summary>

   Une instance séparée de table de routage et de table CEF sur un même routeur. VRF-Lite : des VRF sans MPLS, la séparation est portée saut par saut (VLAN, sous-interfaces). MPLS L3VPN : seuls les routeurs de bordure (PE) connaissent les VRF, le cœur commute des étiquettes.

   </details>
2. Pourquoi `vrf forwarding` efface-t-il les adresses de l'interface ?
   <details><summary>Réponse</summary>

   Parce que l'adresse appartient à une table de routage : en changeant de table, l'interface change de contexte, et IOS supprime la configuration IP pour éviter les incohérences.

   </details>
3. Comment tester la connectivité dans une VRF ?
   <details><summary>Réponse</summary>

   Avec les commandes suivies du mot-clé `vrf` (`ping vrf`, `traceroute vrf`), en précisant la source si besoin, et avec `show ip route vrf`, `show ip arp vrf`, `show ip cef vrf`.

   </details>
4. Comment faire communiquer deux VRF ?
   <details><summary>Réponse</summary>

   Par routes statiques désignant une interface d'une autre VRF, par BGP avec import et export de *route targets*, par un équipement externe (pare-feu) qui relie les VRF, ou par NAT.

   </details>
5. Peut-on faire fuiter des routes entre deux VRF dont les adresses se chevauchent ?
   <details><summary>Réponse</summary>

   Non, pas directement : il faut une traduction d'adresses.

   </details>
6. Quel est l'intérêt d'une VRF de management ?
   <details><summary>Réponse</summary>

   Isoler le trafic d'administration du trafic de production : une erreur de routage dans la production ne coupe pas l'accès aux équipements, et les services d'administration ne sont pas joignables depuis les réseaux des utilisateurs.

   </details>

[Solution complète](../tome-2-ccnp/2.12-vrf-lite/SOLUTION.md)

### 2.13 · [BGP : sessions eBGP et iBGP](../tome-2-ccnp/2.13-bgp-sessions/)

1. Différences entre eBGP et iBGP (TTL, prochain saut, distance administrative, réannonce) ?
   <details><summary>Réponse</summary>

   eBGP : entre AS différents, TTL 1 par défaut, prochain saut remplacé par l'adresse de l'émetteur, distance 20. iBGP : dans le même AS, TTL 255, prochain saut conservé, distance 200, pas de réannonce entre voisins iBGP.

   </details>
2. Pourquoi monter l'iBGP sur des loopbacks ?
   <details><summary>Réponse</summary>

   Pour que la session ne dépende d'aucune interface physique : tant qu'un chemin IGP existe entre les loopbacks, la session tient.

   </details>
3. À quoi sert `next-hop-self` ?
   <details><summary>Réponse</summary>

   À remplacer, dans les annonces iBGP, le prochain saut externe par l'adresse du routeur de bordure, connue de l'IGP.

   </details>
4. Pourquoi une session reste-t-elle en `Active` ? En `Idle` ?
   <details><summary>Réponse</summary>

   `Active` : la connexion TCP n'aboutit pas (adresse ou route manquante, filtrage, authentification, mauvais `update-source`). `Idle` : le routeur n'essaie pas (voisin administrativement désactivé, nombre maximal de préfixes atteint, aucune route vers le voisin, ou attente après une erreur).

   </details>
5. Que fait exactement l'instruction `network` en BGP ?
   <details><summary>Réponse</summary>

   Elle injecte dans BGP un préfixe **présent dans la table de routage** avec exactement ce masque, quelle que soit sa source (connectée, statique, IGP). Elle n'active pas BGP sur des interfaces, contrairement aux IGP.

   </details>
6. Pourquoi faut-il un maillage complet en iBGP ?
   <details><summary>Réponse</summary>

   À cause de la règle de non-réannonce iBGP, qui remplace la détection de boucle par l'AS-path à l'intérieur d'un AS.

   </details>

[Solution complète](../tome-2-ccnp/2.13-bgp-sessions/SOLUTION.md)

### 2.14 · [BGP : attributs et choix du meilleur chemin](../tome-2-ccnp/2.14-bgp-attributs/)

1. Récite l'algorithme de choix du meilleur chemin BGP.
   <details><summary>Réponse</summary>

   Voir la tâche 1.

   </details>
2. Différence entre *weight* et *local preference* ?
   <details><summary>Réponse</summary>

   *Weight* : local au routeur, propre à Cisco, jamais transmis. *Local preference* : attribut standard, transmis à tout l'AS par l'iBGP, jamais envoyé aux voisins eBGP.

   </details>
3. Comment influencer le trafic sortant ? Le trafic entrant ?
   <details><summary>Réponse</summary>

   Sortant : *local preference* (ou *weight* sur un seul routeur). Entrant : AS-path (*prepend*), MED vers un même voisin, annonces plus spécifiques, communautés interprétées par l'opérateur.

   </details>
4. Pourquoi le *prepend* est-il une méthode imprécise ?
   <details><summary>Réponse</summary>

   Parce que chaque AS applique d'abord sa propre politique (préférence locale envers ses clients, ses pairs, ses transitaires) : l'AS-path n'est qu'un critère tardif, que les autres peuvent ignorer.

   </details>
5. Quand le MED est-il comparé ? Que fait `bgp always-compare-med` ?
   <details><summary>Réponse</summary>

   Entre chemins venant du même AS voisin. `always-compare-med` compare le MED quel que soit l'AS voisin.

   </details>
6. Pourquoi un routeur n'annonce-t-il qu'un seul chemin par préfixe ?
   <details><summary>Réponse</summary>

   Parce que BGP est un protocole à vecteur de chemin : chaque routeur annonce sa propre décision. (L'extension *Add-Path* permet d'en annoncer plusieurs, mais n'est pas activée par défaut.)

   </details>

[Solution complète](../tome-2-ccnp/2.14-bgp-attributs/SOLUTION.md)

### 2.15 · [BGP : filtrage, listes de préfixes, AS-path et communautés](../tome-2-ccnp/2.15-bgp-filtrage/)

1. Qu'est-ce qu'une fuite de route (*route leak*) ? Comment un client multiconnecté l'évite-t-il ?
   <details><summary>Réponse</summary>

   Une annonce de routes au-delà de ce que prévoit la relation commerciale : un client qui réannonce les routes d'un opérateur à un autre, par exemple. Le client multiconnecté n'annonce que ses propres préfixes (filtre d'AS-path `^$` ou liste de préfixes en sortie).

   </details>
2. Différence entre `ge` et `le` dans une liste de préfixes ?
   <details><summary>Réponse</summary>

   `ge` : longueur minimale du préfixe comparé ; `le` : longueur maximale. Sans eux, la correspondance est exacte.

   </details>
3. Comment fonctionne une liste d'accès AS-path ? Donne trois expressions utiles.
   <details><summary>Réponse</summary>

   Une liste d'expressions régulières appliquée à l'AS-path. Exemples : `^$` (origine locale), `^65100_` (reçu de 65100), `_65300$` (originé par 65300).

   </details>
4. Qu'est-ce qu'une communauté BGP ? Comment l'utiliser avec un opérateur ?
   <details><summary>Réponse</summary>

   Une étiquette de 32 bits (souvent écrite `ASN:valeur`) attachée à une route. Un opérateur publie la signification des communautés qu'il reconnaît (préférence locale, allongement, non-annonce à certains pairs) : le client marque ses routes pour piloter le traitement chez l'opérateur.

   </details>
5. À quoi sert `maximum-prefix` ?
   <details><summary>Réponse</summary>

   À se protéger d'un voisin qui enverrait par erreur beaucoup plus de préfixes que prévu (fuite, désagrégation), au risque de saturer la mémoire du routeur.

   </details>
6. Comment appliquer une nouvelle politique sans couper une session ?
   <details><summary>Réponse</summary>

   Avec `clear ip bgp … soft in` ou `soft out`, grâce à la capacité *route refresh*.

   </details>

[Solution complète](../tome-2-ccnp/2.15-bgp-filtrage/SOLUTION.md)

### 2.16 · [BGP : double raccordement Internet en double pile](../tome-2-ccnp/2.16-bgp-double-raccordement/)

1. Défaut seul, routes partielles ou table complète : comment choisir ?
   <details><summary>Réponse</summary>

   Selon le besoin de choisir finement la sortie, la puissance des routeurs et la complexité acceptable : défaut seul pour une PME ; routes partielles pour un bon compromis ; table complète pour un opérateur ou un gros multiconnecté qui veut optimiser chaque destination.

   </details>
2. Pourquoi annoncer le PI avec une route statique vers `Null0` ?
   <details><summary>Réponse</summary>

   Pour que le préfixe soit toujours dans la table de routage, donc toujours annoncé, indépendamment de l'état du réseau interne : on évite les annonces instables.

   </details>
3. Comment distribuer la route par défaut d'Internet dans un IGP avec deux sorties ?
   <details><summary>Réponse</summary>

   Chaque bordure l'annonce, sans `always`, avec une métrique qui exprime la préférence, et n'utilise jamais le défaut appris de l'autre bordure en iBGP.

   </details>
4. Qu'est-ce que BFD ? Pourquoi est-il plus rapide que les minuteries BGP ?
   <details><summary>Réponse</summary>

   *Bidirectional Forwarding Detection* : un protocole de détection rapide de panne entre deux voisins, par échange de paquets de contrôle à haute fréquence. BGP s'abonne à BFD et ferme la session dès que BFD signale la panne, au lieu d'attendre son propre *hold time* (180 s par défaut).

   </details>
5. À quoi sert l'annonce conditionnelle ? Quelle est sa limite ?
   <details><summary>Réponse</summary>

   À n'annoncer une route que si une autre est présente (`exist-map`) ou absente (`non-exist-map`) : actif/secours strict. Limite : contrôle périodique (délai), et le marqueur doit refléter fidèlement l'état de l'opérateur.

   </details>
6. Quelles différences de configuration entre BGP IPv4 et IPv6 ?
   <details><summary>Réponse</summary>

   Les sessions IPv6 se montent sur des adresses IPv6, on active les voisins dans `address-family ipv6`, et `network` prend un préfixe IPv6 sans masque séparé. Le prochain saut doit être une adresse IPv6 globale joignable (d'où `next-hop-self` en iBGP).

   </details>

[Solution complète](../tome-2-ccnp/2.16-bgp-double-raccordement/SOLUTION.md)

### 2.17 · [BGP : réflecteurs de routes et MP-BGP IPv6](../tome-2-ccnp/2.17-bgp-rr-ipv6/)

1. Pourquoi les réflecteurs de routes existent-ils ? Quelle règle assouplissent-ils ?
   <details><summary>Réponse</summary>

   Pour éviter le maillage complet iBGP. Ils assouplissent la règle de non-réannonce : un réflecteur peut réannoncer des routes iBGP à ses clients.

   </details>
2. Quelles sont les règles de réflexion entre clients, non-clients et voisins eBGP ?
   <details><summary>Réponse</summary>

   Route d'un client : vers les clients et les non-clients. Route d'un non-client : vers les clients seulement. Route eBGP : vers tous. Le réflecteur n'annonce que son meilleur chemin.

   </details>
3. À quoi servent `ORIGINATOR_ID` et `CLUSTER_LIST` ?
   <details><summary>Réponse</summary>

   À empêcher les boucles à l'intérieur de l'AS : un routeur rejette une route dont il est l'auteur (`ORIGINATOR_ID`), un réflecteur rejette une route qui contient son identifiant de cluster (`CLUSTER_LIST`).

   </details>
4. Un réflecteur modifie-t-il le prochain saut ? Pourquoi ?
   <details><summary>Réponse</summary>

   Non, par défaut : les données doivent aller directement vers le routeur de bordure, pas transiter par le réflecteur.

   </details>
5. Comment transporter IPv6 en BGP ? Quel piège avec une session IPv4 ?
   <details><summary>Réponse</summary>

   Comme une famille d'adresses MP-BGP, de préférence sur des sessions IPv6 entre loopbacks IPv6. Sur une session IPv4, le prochain saut devient une adresse IPv4 mappée, inutilisable sans réécriture.

   </details>
6. Qu'est-ce que le *path hiding* ?
   <details><summary>Réponse</summary>

   Le fait qu'un réflecteur (ou tout routeur BGP) ne réannonce que son meilleur chemin et masque les autres chemins à ses voisins.

   </details>

[Solution complète](../tome-2-ccnp/2.17-bgp-rr-ipv6/SOLUTION.md)

### 2.18 · [NAT avancée : NAT dans les VRF et NAT64](../tome-2-ccnp/2.18-nat-avancee/)

1. Comment la NAT distingue-t-elle deux adresses identiques venant de deux VRF ?
   <details><summary>Réponse</summary>

   Chaque entrée de traduction mémorise la VRF de l'adresse interne. L'adresse globale et le port, eux, sont uniques sur le routeur.

   </details>
2. Que fait le mot-clé `global` dans une route statique de VRF ?
   <details><summary>Réponse</summary>

   Il indique que le prochain saut doit être résolu dans la table de routage globale, et non dans celle de la VRF.

   </details>
3. Différence entre NAT64 avec et sans état ?
   <details><summary>Réponse</summary>

   **Sans état** : traduction un pour un, algorithmique, sans mémoire (il faut une adresse IPv4 par hôte IPv6). **Avec état** : traduction dynamique avec partage d'adresses et de ports, comme une PAT, avec une table d'états.

   </details>
4. Qu'est-ce que DNS64 ?
   <details><summary>Réponse</summary>

   Un serveur DNS qui synthétise des enregistrements AAAA à partir d'enregistrements A, en préfixant l'adresse IPv4 par le préfixe NAT64.

   </details>
5. Qu'est-ce que le *hairpinning* ?
   <details><summary>Réponse</summary>

   L'accès à un serveur interne par son adresse publique, depuis l'intérieur : le flux doit « faire demi-tour » sur le routeur de bordure.

   </details>
6. Quels protocoles posent problème avec la NAT, et pourquoi ?
   <details><summary>Réponse</summary>

   Ceux qui transportent des adresses ou des ports dans leurs données (FTP actif, SIP, H.323) : il faut des *ALG* (passerelles applicatives) qui réécrivent le contenu. Et IPsec en mode AH (l'en-tête protégé change) ou ESP sans NAT-T (pas de port à traduire).

   </details>

[Solution complète](../tome-2-ccnp/2.18-nat-avancee/SOLUTION.md)

### 2.19 · [IPv6 avancé : délégation de préfixe, options DHCPv6 et tunnel 6in4](../tome-2-ccnp/2.19-ipv6-avance/)

1. Qu'est-ce que la délégation de préfixe DHCPv6 ? Qui l'utilise ?
   <details><summary>Réponse</summary>

   Un mécanisme DHCPv6 par lequel un routeur (le délégant, souvent l'opérateur) attribue un préfixe entier à un autre routeur (le demandeur, souvent la box ou le routeur client), qui le découpe pour ses réseaux.

   </details>
2. Que signifient les drapeaux M et O ? Le bit A ?
   <details><summary>Réponse</summary>

   M : adresse par DHCPv6. O : autres paramètres par DHCPv6. A (par préfixe) : autoconfiguration SLAAC autorisée avec ce préfixe.

   </details>
3. Différence entre DHCPv6 sans état et avec état ?
   <details><summary>Réponse</summary>

   **Sans état** : le serveur ne fournit que des options, sans attribuer ni mémoriser d'adresse. **Avec état** : le serveur attribue les adresses et tient une table des baux.

   </details>
4. Pourquoi DHCPv6 ne fournit-il pas de passerelle par défaut ?
   <details><summary>Réponse</summary>

   Parce qu'en IPv6, la passerelle est découverte par les annonces de routeur (NDP) : c'est le rôle des routeurs eux-mêmes, avec leur adresse *link-local*.

   </details>
5. Qu'est-ce qu'un préfixe général dans IOS ?
   <details><summary>Réponse</summary>

   Un nom donné à un préfixe (appris par délégation ou déclaré à la main), qu'on réutilise dans les adresses des interfaces : on change le préfixe à un seul endroit.

   </details>
6. Quelles méthodes de transition IPv6 connais-tu ?
   <details><summary>Réponse</summary>

   Double pile, tunnels (6in4, GRE, 6rd, et les anciens 6to4, ISATAP, Teredo), traduction (NAT64, 464XLAT, MAP-E, MAP-T).

   </details>

[Solution complète](../tome-2-ccnp/2.19-ipv6-avance/SOLUTION.md)

### 2.20 · [Tunnels GRE : routage par-dessus, routage récursif et MTU](../tome-2-ccnp/2.20-gre/)

1. Qu'est-ce que le routage récursif dans un tunnel ? Comment l'éviter ?
   <details><summary>Réponse</summary>

   Le cas où la meilleure route vers la destination du tunnel passe par le tunnel lui-même. On l'évite en n'annonçant pas l'*underlay* dans l'IGP de l'*overlay*, avec une route hôte vers la destination, ou avec une *front-door VRF*.

   </details>
2. Pourquoi faire passer un protocole de routage dans un tunnel GRE plutôt que dans un tunnel IPsec pur ?
   <details><summary>Réponse</summary>

   Parce que GRE fournit une interface qui transporte le multicast, et donc les protocoles de routage dynamiques ; un tunnel IPsec pur (crypto map) ne chiffre que de l'unicast désigné par une ACL.

   </details>
3. Différence entre `ip mtu` et `ip tcp adjust-mss` ?
   <details><summary>Réponse</summary>

   `ip mtu` limite la taille des paquets IP (fragmentation ou ICMP) ; `ip tcp adjust-mss` réécrit la MSS des SYN TCP, pour que les extrémités n'envoient jamais de segments trop gros.

   </details>
4. Qu'est-ce que la découverte de MTU (PMTUD) ? Pourquoi est-elle souvent cassée ?
   <details><summary>Réponse</summary>

   La découverte de la MTU du chemin : l'émetteur envoie avec DF et réduit sa taille à chaque ICMP « fragmentation nécessaire ». Elle casse quand ces ICMP sont filtrés.

   </details>
5. À quoi servent les *keepalives* GRE ?
   <details><summary>Réponse</summary>

   À faire passer l'interface tunnel à *down* quand l'autre extrémité ne répond plus, pour que les routes statiques qui en dépendent soient retirées.

   </details>
6. Qu'est-ce qu'une *front-door VRF* ?
   <details><summary>Réponse</summary>

   Une VRF qui contient l'interface physique vers Internet et sert de transport aux tunnels, séparée de la table qui contient l'*overlay* : plus de routage récursif possible, et une meilleure sécurité.

   </details>

[Solution complète](../tome-2-ccnp/2.20-gre/SOLUTION.md)

### 2.21 · [DMVPN : phases 1, 2 et 3, protégé par IPsec](../tome-2-ccnp/2.21-dmvpn/)

1. Que sont mGRE et NHRP ? Quel est le rôle de chacun ?
   <details><summary>Réponse</summary>

   **mGRE** : une seule interface tunnel GRE capable d'encapsuler vers plusieurs destinations. **NHRP** : le protocole qui fait correspondre une adresse de tunnel à une adresse publique (NBMA), comme ARP pour un réseau multipoint.

   </details>
2. Différences entre les phases 1, 2 et 3 du DMVPN ?
   <details><summary>Réponse</summary>

   Voir le tableau de la tâche 10.

   </details>
3. Pourquoi faut-il désactiver le *split horizon* sur le hub avec EIGRP ?
   <details><summary>Réponse</summary>

   Parce que le hub reçoit les routes des agences et doit les réannoncer par la même interface tunnel.

   </details>
4. Comment se crée un tunnel entre deux agences en phase 3 ?
   <details><summary>Réponse</summary>

   Le premier paquet passe par le hub, qui envoie une redirection ; l'agence demande la résolution de la destination, l'autre agence répond directement, et une route NHRP plus précise que le résumé est installée ; IKE monte ensuite les SA entre les deux agences.

   </details>
5. Pourquoi IPsec en mode transport dans un DMVPN ?
   <details><summary>Réponse</summary>

   Parce que GRE fournit déjà l'en-tête externe : le mode transport économise un en-tête IP.

   </details>
6. Que se passe-t-il si le hub tombe ?
   <details><summary>Réponse</summary>

   Les agences perdent leurs routes (sauf les tunnels directs déjà établis, jusqu'à leur expiration) et ne peuvent plus créer de nouveaux tunnels. D'où les architectures à deux hubs.

   </details>

[Solution complète](../tome-2-ccnp/2.21-dmvpn/SOLUTION.md)

### 2.22 · [IPsec avancé : VTI, IKEv2 et FlexVPN](../tome-2-ccnp/2.22-ipsec-flexvpn/)

1. Quelles sont les phases d'IKEv2 (IKE_SA_INIT, IKE_AUTH) ? Qu'est-ce qu'une *child SA* ?
   <details><summary>Réponse</summary>

   **IKE_SA_INIT** : négociation des algorithmes et échange Diffie-Hellman (SA IKE). **IKE_AUTH** : authentification mutuelle et création de la première *child SA* (la SA IPsec qui chiffre les données). Les *child SA* suivantes (renouvellements) passent par CREATE_CHILD_SA.

   </details>
2. Différence entre IKEv1 et IKEv2 ?
   <details><summary>Réponse</summary>

   IKEv2 : 4 messages au lieu de 6 à 9, mécanismes anti-déni de service, NAT-T et DPD intégrés, authentifications différentes de chaque côté, configuration distribuée (attributs).

   </details>
3. Qu'est-ce que PFS ?
   <details><summary>Réponse</summary>

   Le renouvellement des clés par un nouvel échange Diffie-Hellman pour chaque *child SA*, pour que la compromission d'une clé ne révèle pas le trafic passé.

   </details>
4. VTI statique, VTI dynamique, *crypto map* : quand utiliser quoi ?
   <details><summary>Réponse</summary>

   **VTI statique** : un tunnel vers un pair connu. **VTI dynamique** (*virtual-template*) : un concentrateur qui accepte de nombreux pairs. ***Crypto map*** : interopérabilité avec des équipements qui n'ont pas de VTI, ou politiques par flux complexes.

   </details>
5. Comment FlexVPN distribue-t-il les routes sans protocole de routage ?
   <details><summary>Réponse</summary>

   Par des attributs de configuration échangés pendant IKE_AUTH : chaque côté annonce des préfixes, et IOS installe des routes statiques vers le tunnel.

   </details>
6. À quoi sert DPD ?
   <details><summary>Réponse</summary>

   À détecter qu'un pair ne répond plus, pour détruire les SA et permettre une reconnexion ou une bascule.

   </details>

[Solution complète](../tome-2-ccnp/2.22-ipsec-flexvpn/SOLUTION.md)

### 2.23 · [Dépannage des VPN : DMVPN, NHRP, IKEv2 et IPsec](../tome-2-ccnp/2.23-depannage-vpn/)

1. Quelle méthode suis-tu pour dépanner un tunnel IPsec ?
   <details><summary>Réponse</summary>

   Du bas vers le haut : transport (joignabilité des adresses publiques, filtrage UDP 500, 4500 et ESP), IKE (SA établie), IPsec (compteurs dans les deux sens), puis le protocole porté (GRE, NHRP), puis le routage.

   </details>
2. Que signifie une SA IKE établie, mais des compteurs `decaps` à zéro ?
   <details><summary>Réponse</summary>

   Que le trafic chiffré part, mais que rien ne revient : un filtrage d'ESP, un problème de routage de retour, ou une SA désynchronisée (que `clear crypto session` règle).

   </details>
3. Comment savoir si un problème vient de NHRP ou de l'IPsec ?
   <details><summary>Réponse</summary>

   Si la SA IKE et les compteurs IPsec sont bons, le problème est au-dessus (NHRP, routage) ; `show dmvpn` montre un état `NHRP` ou `IKE` selon l'étape bloquante.

   </details>
4. Qu'est-ce que NAT-T, et quand le forcer ?
   <details><summary>Réponse</summary>

   *NAT Traversal* : l'encapsulation d'ESP dans UDP 4500, normalement activée quand un NAT est détecté entre les pairs. On la force quand ESP est filtré sans NAT.

   </details>
5. Quels messages de `debug crypto ikev2` indiquent une erreur de clé ? Une erreur de proposition ?
   <details><summary>Réponse</summary>

   Clé : `AUTHENTICATION_FAILED` pendant IKE_AUTH. Proposition : `NO_PROPOSAL_CHOSEN` pendant IKE_SA_INIT (ou pendant la création de la *child SA* si c'est la partie IPsec qui diffère).

   </details>
6. Comment vérifier qu'un tunnel direct entre agences a bien été créé ?
   <details><summary>Réponse</summary>

   Une entrée dynamique dans `show dmvpn` (attribut `D` et `T`), une route `H` dans la table, une SA IKEv2 vers l'autre agence, et un `traceroute` en un seul saut.

   </details>

[Solution complète](../tome-2-ccnp/2.23-depannage-vpn/SOLUTION.md)

### 2.24 · [QoS : classification, marquage, files d'attente et lissage](../tome-2-ccnp/2.24-qos/)

1. Quels sont les trois modèles de QoS ? Lequel est utilisé en entreprise ?
   <details><summary>Réponse</summary>

   *Best effort* (aucune QoS), IntServ (réservation par flux avec RSVP, ne passe pas à l'échelle) et DiffServ (classes marquées, traitement par saut). L'entreprise utilise DiffServ.

   </details>
2. Différence entre *policing* et *shaping* ?
   <details><summary>Réponse</summary>

   Le *policer* détruit ou remarque l'excédent immédiatement, sans délai ajouté. Le *shaper* met l'excédent en file d'attente et le transmet plus tard, au prix d'un délai ; il ne s'applique qu'en sortie.

   </details>
3. Qu'est-ce que LLQ ? Pourquoi la file prioritaire est-elle limitée ?
   <details><summary>Réponse</summary>

   *Low Latency Queuing* : CBWFQ plus une file à priorité stricte. Elle est limitée (*policer* implicite) pour qu'un excès de trafic prioritaire n'affame pas les autres classes.

   </details>
4. Où placer la frontière de confiance ?
   <details><summary>Réponse</summary>

   Le plus près possible de la source : au port d'accès, avec une confiance conditionnelle envers les téléphones et une réécriture de tout le reste.

   </details>
5. Que fait WRED, et pourquoi n'en met-on pas sur la voix ?
   <details><summary>Réponse</summary>

   WRED détruit aléatoirement des paquets avant que la file soit pleine, pour ralentir certaines sessions TCP plutôt que toutes à la fois (synchronisation globale). La voix est en UDP : ses pertes ne ralentissent rien, elles dégradent seulement l'appel. Elle est protégée par la file prioritaire.

   </details>
6. Pourquoi un lien Ethernet à 1 Gbit/s vendu 100 Mbit/s par l'opérateur a-t-il besoin d'un lisseur ?
   <details><summary>Réponse</summary>

   Parce que l'interface émettra à 1 Gbit/s et que l'opérateur détruira l'excédent sans tenir compte des classes. Le lisseur ramène le débit au contrat, pour que la congestion (et le choix de ce qui est perdu) se produise chez nous.

   </details>

[Solution complète](../tome-2-ccnp/2.24-qos/SOLUTION.md)

### 2.25 · [Multicast : IGMP, PIM-SM, RPF et SSM](../tome-2-ccnp/2.25-multicast/)

1. Pourquoi le multicast plutôt que l'unicast ou le *broadcast* ?
   <details><summary>Réponse</summary>

   Une seule copie par lien, quel que soit le nombre de récepteurs ; contrairement au *broadcast*, seuls les abonnés reçoivent, et le multicast traverse les routeurs.

   </details>
2. Différence entre arbre partagé et arbre de plus court chemin ?
   <details><summary>Réponse</summary>

   L'arbre partagé passe par le RP, (\*,G), avec un état par groupe ; l'arbre de plus court chemin part de la source, (S,G), avec un état par source mais un chemin optimal.

   </details>
3. Qu'est-ce que le contrôle RPF, et à quoi sert-il ?
   <details><summary>Réponse</summary>

   Un paquet multicast n'est accepté que s'il arrive par l'interface menant à la source (ou au RP pour l'arbre partagé). Cela évite les boucles et les doublons.

   </details>
4. Rôle du RP ? Du DR côté source et côté récepteurs ?
   <details><summary>Réponse</summary>

   Le RP est le point de rendez-vous entre sources et récepteurs en ASM. Le DR côté source enregistre la source auprès du RP ; le DR côté récepteurs envoie les *joins* vers le RP ou la source.

   </details>
5. Différence entre IGMPv2 et IGMPv3 ? Entre ASM et SSM ?
   <details><summary>Réponse</summary>

   IGMPv3 permet de choisir les sources (INCLUDE, EXCLUDE). L'ASM (*Any-Source Multicast*) a besoin d'un RP pour découvrir les sources ; le SSM, non : le récepteur connaît la source.

   </details>
6. Comment dépanner un récepteur qui ne reçoit rien ?
   <details><summary>Réponse</summary>

   Du récepteur vers la source : l'abonnement IGMP est-il connu (`show ip igmp groups`) ? Le *querier* et la version sont-ils bons ? Les voisins PIM sont-ils là ? Le RP est-il connu (`show ip pim rp mapping`) ? Le contrôle RPF vers le RP et vers la source est-il bon (`show ip rpf`) ? Les compteurs (`show ip mroute count`) montrent-ils des échecs RPF ? Le TTL est-il suffisant ?

   </details>

[Solution complète](../tome-2-ccnp/2.25-multicast/SOLUTION.md)

### 2.26 · [Observer le trafic : SPAN, RSPAN, ERSPAN, Flexible NetFlow et debug conditionnel](../tome-2-ccnp/2.26-span-netflow/)

1. Différence entre SPAN, RSPAN et ERSPAN ?
   <details><summary>Réponse</summary>

   SPAN : source et destination sur le même switch. RSPAN : à travers des switchs, dans un VLAN dédié. ERSPAN : à travers un réseau routé, dans GRE.

   </details>
2. NetFlow ou capture de paquets : quand utiliser quoi ?
   <details><summary>Réponse</summary>

   NetFlow donne une vue d'ensemble (qui parle à qui, combien, quand) sur de longues durées et à grande échelle. La capture donne le contenu exact des paquets, pour une analyse fine et ponctuelle.

   </details>
3. Qu'est-ce qu'un flux pour NetFlow ? Différence entre `match` et `collect` ?
   <details><summary>Réponse</summary>

   Un ensemble de paquets qui partagent les mêmes valeurs pour les champs `match` (la clé du flux). Les champs `collect` sont des informations ajoutées au flux (compteurs, horodatages, interface de sortie), qui n'en créent pas de nouveaux.

   </details>
4. Pourquoi NetFlow v9 et IPFIX utilisent-ils des *templates* ?
   <details><summary>Réponse</summary>

   Pour décrire le format des enregistrements : le collecteur sait les décoder quels que soient les champs choisis, et de nouveaux champs s'ajoutent sans changer de version.

   </details>
5. Pourquoi `debug ip packet` ne montre-t-il pas tout le trafic ?
   <details><summary>Réponse</summary>

   Parce qu'il ne voit que les paquets traités par le processeur de contrôle ; le trafic en transit est commuté par CEF ou par le matériel (QFP sur IOS-XE).

   </details>
6. Comment dépanner une perte de paquets dans le plan de données d'un routeur IOS-XE ?
   <details><summary>Réponse</summary>

   Avec le *packet trace* (`debug platform condition` et `debug platform packet-trace`), complété par les compteurs de pertes du plan de données (`show platform hardware qfp active statistics drop`).

   </details>

[Solution complète](../tome-2-ccnp/2.26-span-netflow/SOLUTION.md)

### 2.27 · [Gestion sécurisée : VRF de gestion, SSH, NTP authentifié, Syslog et SNMPv3 avancés](../tome-2-ccnp/2.27-gestion-securisee/)

1. Pourquoi une VRF de gestion ? Quels services faut-il rendre « VRF-aware » ?
   <details><summary>Réponse</summary>

   Séparer le trafic d'administration du trafic de production : l'administration reste possible quand la production est en panne, et les services de gestion ne sont pas exposés aux utilisateurs. SSH (VTY), NTP, Syslog, SNMP, AAA, TFTP/SCP, DNS doivent savoir sortir par la VRF.

   </details>
2. Différence entre les types 5, 7, 8 et 9 des mots de passe Cisco ?
   <details><summary>Réponse</summary>

   Type 7 : brouillage réversible. Type 5 : MD5 salé, devenu faible. Type 8 : PBKDF2-SHA-256. Type 9 : scrypt, le plus résistant (recommandé).

   </details>
3. Pourquoi l'heure est-elle critique en sécurité ? Que se passe-t-il pour les certificats si l'horloge dérive ?
   <details><summary>Réponse</summary>

   Pour corréler les journaux entre équipements et reconstituer un incident, et parce que les certificats, Kerberos ou les mots de passe à usage unique dépendent de l'heure : une horloge fausse fait refuser des certificats valides (ou accepter des certificats expirés).

   </details>
4. Qu'est-ce que la strate NTP ? Que fait `ntp master` ?
   <details><summary>Réponse</summary>

   La distance à une horloge de référence (strate 0 : GPS, horloge atomique ; strate 1 : le serveur qui y est relié). `ntp master <strate>` fait servir au routeur sa propre horloge interne, à défaut de mieux.

   </details>
5. Quels sont les niveaux de gravité Syslog ? Que signifie `logging trap informational` ?
   <details><summary>Réponse</summary>

   0 *emergencies*, 1 *alerts*, 2 *critical*, 3 *errors*, 4 *warnings*, 5 *notifications*, 6 *informational*, 7 *debugging*. `logging trap informational` envoie au serveur les niveaux 0 à 6.

   </details>
6. SNMPv3 : différence entre `noAuthNoPriv`, `authNoPriv` et `authPriv` ? Qu'est-ce qu'une vue ?
   <details><summary>Réponse</summary>

   `noAuthNoPriv` : nom d'utilisateur seul. `authNoPriv` : authentification (HMAC), contenu en clair. `authPriv` : authentification et chiffrement. Une vue est la liste des branches de la MIB accessibles (incluses ou exclues), en lecture, écriture ou notification.

   </details>

[Solution complète](../tome-2-ccnp/2.27-gestion-securisee/SOLUTION.md)

### 2.28 · [AAA avancé : TACACS+ et RADIUS avec des serveurs Linux](../tome-2-ccnp/2.28-aaa-tacacs-radius/)

1. Que signifient les trois A d'AAA ?
   <details><summary>Réponse</summary>

   *Authentication* (qui es-tu ?), *Authorization* (qu'as-tu le droit de faire ?), *Accounting* (qu'as-tu fait ?).

   </details>
2. Pourquoi TACACS+ pour l'administration des équipements, et RADIUS pour l'accès au réseau ?
   <details><summary>Réponse</summary>

   TACACS+ sépare les fonctions et autorise chaque commande, avec une trace complète, et chiffre tout le paquet. RADIUS est standard, léger, pris en charge partout et porte EAP : c'est le protocole de l'accès au réseau.

   </details>
3. Dans `aaa authentication login default group TAC-SRV local`, quand le compte local est-il utilisé ?
   <details><summary>Réponse</summary>

   Uniquement quand le groupe TACACS+ renvoie une **erreur** (aucun serveur joignable ou réponse invalide), jamais quand il refuse l'utilisateur.

   </details>
4. Pourquoi une liste dédiée à la console ?
   <details><summary>Réponse</summary>

   Pour garder un accès de dernier recours qui ne dépend ni du réseau ni du serveur, et ne pas subir l'autorisation des commandes en cas de panne.

   </details>
5. Que se passe-t-il si on configure `aaa authorization commands 15` sans compte de secours ?
   <details><summary>Réponse</summary>

   Si le serveur est injoignable et qu'aucune méthode de secours n'existe, plus aucune commande de niveau 15 n'est autorisée, y compris pour corriger le problème. D'où `local` (ou `if-authenticated`) en dernière méthode.

   </details>
6. Comment un serveur RADIUS donne-t-il un niveau de privilège à un administrateur Cisco ?
   <details><summary>Réponse</summary>

   Par l'attribut propriétaire `Cisco-AVPair = "shell:priv-lvl=<n>"` (ou `Service-Type = Administrative-User` pour le niveau 15), lu à condition que `aaa authorization exec` soit configuré.

   </details>

[Solution complète](../tome-2-ccnp/2.28-aaa-tacacs-radius/SOLUTION.md)

### 2.29 · [Protéger l'infrastructure : ACL avancées, uRPF et CoPP](../tome-2-ccnp/2.29-acl-urpf-copp/)

1. Où placer une ACL étendue ? Une ACL standard ?
   <details><summary>Réponse</summary>

   Étendue : au plus près de la **source** du trafic à filtrer, pour le détruire tôt. Standard : au plus près de la **destination**, car elle ne regarde que la source et bloquerait sinon trop de chemins.

   </details>
2. À quoi servent les groupes d'objets ?
   <details><summary>Réponse</summary>

   À nommer des ensembles d'adresses et de services, et à écrire des règles qui se lisent comme une politique. Ajouter un serveur ne change qu'un groupe, pas les règles.

   </details>
3. Pourquoi une ACL IPv6 doit-elle laisser passer la découverte des voisins et *packet-too-big* ?
   <details><summary>Réponse</summary>

   Parce qu'IPv6 n'a pas d'ARP : la résolution d'adresses et la détection des routeurs passent par ICMPv6. Et parce que seule la source fragmente : sans *packet-too-big*, les gros paquets disparaissent sans explication.

   </details>
4. Différence entre uRPF strict et souple ?
   <details><summary>Réponse</summary>

   Strict : la route vers la source doit passer par l'interface d'arrivée. Souple : la source doit seulement exister dans la table de routage.

   </details>
5. Qu'est-ce que BCP 38 ?
   <details><summary>Réponse</summary>

   La bonne pratique (RFC 2827) qui demande à chaque réseau de ne laisser sortir que des paquets dont la source lui appartient, pour empêcher l'usurpation d'adresses.

   </details>
6. Qu'est-ce que le plan de contrôle, et pourquoi le protéger ?
   <details><summary>Réponse</summary>

   La partie du routeur qui fait tourner les protocoles (routage, ARP, gestion) sur son processeur. Il est bien moins rapide que le plan de données : un flot de paquets qui lui sont destinés peut le saturer et faire tomber le réseau.

   </details>

[Solution complète](../tome-2-ccnp/2.29-acl-urpf-copp/SOLUTION.md)

### 2.30 · [IPv6 First Hop Security : RA Guard, DHCPv6 Guard et Source Guard](../tome-2-ccnp/2.30-ipv6-fhs/)

1. Pourquoi l'IPv6 sur un réseau « IPv4 seulement » est-il quand même un risque ?
   <details><summary>Réponse</summary>

   La plupart des systèmes ont IPv6 activé par défaut et lui donnent la priorité. Un attaquant qui envoie des RA crée un réseau IPv6 parallèle, que les protections IPv4 ne voient pas.

   </details>
2. Que fait RA Guard ? Où l'appliquer ?
   <details><summary>Réponse</summary>

   Il détruit les annonces de routeur reçues sur les ports où aucun routeur ne doit se trouver. On l'applique sur tous les ports d'accès (rôle *host*), et on déclare les ports vers les vrais routeurs (rôle *router*).

   </details>
3. Qu'est-ce que la table de liaisons, et qui l'utilise ?
   <details><summary>Réponse</summary>

   La liste des liaisons adresse IP, adresse MAC, port et VLAN, apprises en écoutant ND, DHCP et ARP. L'inspection ND, Source Guard, et d'autres fonctions (802.1X, ISE) l'utilisent.

   </details>
4. Différence entre DHCPv6 Guard et DHCP Snooping ?
   <details><summary>Réponse</summary>

   Même principe : seuls les ports déclarés peuvent répondre comme serveur. DHCP Snooping construit en plus la table de liaisons IPv4 ; en IPv6, c'est SISF qui s'en charge pour toutes les sources.

   </details>
5. Qu'est-ce que DAD ? Pourquoi un attaquant le désactive-t-il ?
   <details><summary>Réponse</summary>

   *Duplicate Address Detection* : avant d'utiliser une adresse, l'hôte demande si quelqu'un l'utilise déjà. L'attaquant le désactive pour s'approprier une adresse déjà utilisée.

   </details>
6. Quelles sont les limites de RA Guard ?
   <details><summary>Réponse</summary>

   Il ne protège que les ports où il est appliqué (pas les hôtes connectés par un autre chemin, ni les réseaux sans fil sans protection équivalente), peut être contourné par fragmentation ou en-têtes d'extension, et ne fait rien contre une RA déjà acceptée.

   </details>

[Solution complète](../tome-2-ccnp/2.30-ipv6-fhs/SOLUTION.md)

### 2.31 · [Cisco ISE : déploiement et administration des équipements (TACACS+)](../tome-2-ccnp/2.31-ise-premiers-pas/)

1. Quelles sont les *personas* d'ISE ?
   <details><summary>Réponse</summary>

   *Administration* (PAN), *Monitoring* (MnT), *Policy Service* (PSN) et pxGrid.

   </details>
2. Pourquoi ISE exige-t-il DNS et NTP dès l'installation ?
   <details><summary>Réponse</summary>

   Pour les certificats, Active Directory, la réplication entre nœuds et la corrélation des journaux.

   </details>
3. Qu'est-ce qu'un *policy set* ? Comment est-il choisi ?
   <details><summary>Réponse</summary>

   Un ensemble de règles d'authentification et d'autorisation, choisi par une condition (type ou emplacement d'équipement, protocole, SSID…). Les *policy sets* sont évalués de haut en bas, et le premier dont la condition est vraie s'applique.

   </details>
4. Différence entre un *command set* et un profil TACACS+ (*shell profile*) ?
   <details><summary>Réponse</summary>

   Le profil donne les attributs de la session (niveau de privilège) ; le *command set* filtre chaque commande.

   </details>
5. Où chercher quand un administrateur ne peut pas se connecter ?
   <details><summary>Réponse</summary>

   Dans les *Live Logs* d'ISE (motif d'échec, règle appliquée), puis sur l'équipement : `debug aaa authentication`, `debug tacacs`, `show tacacs`. Si rien n'apparaît dans ISE : joignabilité, adresse source, clé, équipement non déclaré.

   </details>
6. Quelles licences ISE existent, et à quoi servent-elles ?
   <details><summary>Réponse</summary>

   *Essentials*, *Advantage* et *Premier* (par session simultanée), plus *Device Admin* (TACACS+, par nœud) et les licences de machine virtuelle. L'évaluation de 90 jours donne tout.

   </details>

[Solution complète](../tome-2-ccnp/2.31-ise-premiers-pas/SOLUTION.md)

### 2.32 · [Contrôle d'accès au réseau : 802.1X, MAB et VLAN dynamiques avec ISE](../tome-2-ccnp/2.32-dot1x-mab-ise/)

1. Quels sont les trois rôles de 802.1X ? Quel protocole entre chacun ?
   <details><summary>Réponse</summary>

   Le **supplicant** (le poste), l'**authentificateur** (le switch) et le **serveur d'authentification** (ISE). EAPOL entre le poste et le switch, RADIUS (EAP encapsulé) entre le switch et ISE.

   </details>
2. Différence entre PEAP et EAP-TLS ?
   <details><summary>Réponse</summary>

   PEAP construit un tunnel TLS avec le certificat du **serveur** seul, puis authentifie l'utilisateur par mot de passe (MSCHAPv2) à l'intérieur. EAP-TLS authentifie les **deux** côtés par certificat : plus sûr, mais il faut une infrastructure de certificats.

   </details>
3. Qu'est-ce que MAB, et pourquoi est-ce une authentification faible ?
   <details><summary>Réponse</summary>

   L'authentification par l'adresse MAC, pour les équipements sans supplicant. Une adresse MAC se lit et se recopie facilement : on limite donc fortement les droits (VLAN dédié, dACL) et on complète par le profilage.

   </details>
4. Comment ISE place-t-il un poste dans un VLAN ?
   <details><summary>Réponse</summary>

   En renvoyant dans l'`Access-Accept` les attributs de tunnel (`Tunnel-Type`, `Tunnel-Medium-Type`, `Tunnel-Private-Group-ID`), que le switch applique au port grâce à `aaa authorization network`.

   </details>
5. Qu'est-ce qu'un CoA ?
   <details><summary>Réponse</summary>

   Un message RADIUS envoyé par le serveur vers l'équipement réseau pour modifier une session en cours : réauthentifier, déconnecter, changer ses droits.

   </details>
6. Comment dépannes-tu un poste qui n'arrive pas à se connecter ?
   <details><summary>Réponse</summary>

   Sur le switch : `show authentication sessions interface … details` (méthode, état, VLAN), `debug dot1x`, `debug radius`. Dans ISE : *Live Logs* (motif et étapes), *Live Sessions*. Puis le poste : supplicant actif, identifiants, certificat. Et vérifier que les trames EAPOL arrivent bien au switch.

   </details>

[Solution complète](../tome-2-ccnp/2.32-dot1x-mab-ise/SOLUTION.md)

### 2.33 · [Segmentation : VRF-Lite, routeur de fusion et pare-feu à zones](../tome-2-ccnp/2.33-segmentation/)

1. Qu'est-ce que VRF-Lite ? Différence avec MPLS L3VPN ?
   <details><summary>Réponse</summary>

   Plusieurs tables de routage indépendantes sur un même équipement, sans MPLS ni MP-BGP : chaque VRF doit être prolongée lien par lien (VLAN de transit, sous-interfaces). MPLS L3VPN transporte les VRF à travers un cœur partagé avec des étiquettes, et MP-BGP échange les routes.

   </details>
2. Qu'est-ce qu'un routeur de fusion ?
   <details><summary>Réponse</summary>

   Un routeur (ou un pare-feu) qui connaît les routes de plusieurs VRF et permet, de façon contrôlée, les échanges entre elles et vers les services partagés.

   </details>
3. Comment fonctionne un pare-feu à états ?
   <details><summary>Réponse</summary>

   Il mémorise chaque session ouverte (adresses, ports, état TCP) et n'autorise en retour que les paquets qui appartiennent à une session connue.

   </details>
4. Que se passe-t-il entre deux zones sans `zone-pair` ?
   <details><summary>Réponse</summary>

   Tout est refusé.

   </details>
5. Qu'est-ce qu'une SGT ? Pourquoi est-elle plus souple qu'une ACL par adresse ?
   <details><summary>Réponse</summary>

   Une étiquette qui représente le rôle d'un utilisateur ou d'un équipement, attribuée par ISE. Les règles s'écrivent entre rôles, une seule fois, quels que soient les adresses, les VLAN et les sites.

   </details>
6. Différence entre MACsec et IPsec ?
   <details><summary>Réponse</summary>

   MACsec chiffre la couche 2 lien par lien, en matériel, à très haut débit. IPsec chiffre la couche 3 de bout en bout à travers des réseaux routés (Internet), avec plus de surcoût.

   </details>

[Solution complète](../tome-2-ccnp/2.33-segmentation/SOLUTION.md)

### 2.34 · [Sans-fil avancé : WPA3, itinérance entre contrôleurs, ancre invités et FlexConnect](../tome-2-ccnp/2.34-sans-fil-9800/)

1. Qu'est-ce que CAPWAP ? Quels ports ?
   <details><summary>Réponse</summary>

   *Control And Provisioning of Wireless Access Points* : le protocole entre les bornes légères et le contrôleur. UDP 5246 (contrôle, chiffré en DTLS) et 5247 (données).

   </details>
2. Différence entre itinérance L2 et L3 ?
   <details><summary>Réponse</summary>

   L2 : le client reste dans le même sous-réseau, le nouveau contrôleur le reprend simplement. L3 : le sous-réseau change, le client garde son adresse grâce à un tunnel entre le contrôleur d'origine (ancre) et le nouveau (étranger).

   </details>
3. Qu'apporte WPA3 par rapport à WPA2 ?
   <details><summary>Réponse</summary>

   SAE contre les attaques par dictionnaire, PMF obligatoire, OWE pour les réseaux ouverts, une suite 192 bits pour l'entreprise.

   </details>
4. À quoi sert un contrôleur d'ancrage ?
   <details><summary>Réponse</summary>

   À faire sortir le trafic d'un WLAN (souvent les invités) toujours au même endroit, isolé du réseau interne.

   </details>
5. Quand choisir FlexConnect plutôt que le mode local ?
   <details><summary>Réponse</summary>

   Pour les sites distants sans contrôleur, quand on ne veut pas faire remonter tout le trafic des clients par le WAN, et pour survivre à une coupure du WAN.

   </details>
6. Pourquoi le profil de politique est-il séparé du WLAN sur le 9800 ?
   <details><summary>Réponse</summary>

   Pour réutiliser : un même WLAN peut être associé à des profils différents selon les sites (VLAN, commutation locale ou centrale), grâce aux étiquettes.

   </details>

[Solution complète](../tome-2-ccnp/2.34-sans-fil-9800/SOLUTION.md)

### 2.35 · [Architectures : conception, SD-Access, SD-WAN et raccordement au cloud](../tome-2-ccnp/2.35-architectures-cloud/)

1. Différence entre une architecture à deux et à trois niveaux ?
   <details><summary>Réponse</summary>

   Deux niveaux : la distribution et le cœur sont confondus, pour les campus d'un seul bâtiment. Trois niveaux : un cœur dédié relie plusieurs distributions, ce qui passe à l'échelle.

   </details>
2. Quels sont les plans de SD-Access, et quels protocoles les portent ?
   <details><summary>Réponse</summary>

   Contrôle : LISP. Données : VXLAN. Politique : TrustSec (SGT dans l'en-tête VXLAN).

   </details>
3. Quels sont les composants de SD-WAN Cisco ?
   <details><summary>Réponse</summary>

   SD-WAN Manager (administration), Controller (contrôle, OMP), Validator (orchestration), WAN Edge (données).

   </details>
4. Comment raccorder un site à un cloud public ? Avantages et limites de chaque solution ?
   <details><summary>Réponse</summary>

   VPN par Internet (rapide, bon marché, sans garantie), liaison dédiée (performances garanties, coût et délais), SD-WAN avec rampes vers le cloud (agences nombreuses), SASE (utilisateurs nomades, sécurité en service).

   </details>
5. Comment rendre un lien actif et l'autre de secours avec BGP, dans les deux sens ?
   <details><summary>Réponse</summary>

   *Local preference* sur les routes reçues pour le sens sortant ; *AS-path prepend* (ou MED, communautés) sur les annonces pour le sens entrant.

   </details>
6. Qu'est-ce que le modèle de responsabilité partagée ?
   <details><summary>Réponse</summary>

   Le fournisseur sécurise l'infrastructure qu'il opère ; le client reste responsable de ce qu'il configure et dépose : systèmes (en IaaS), données, identités, droits d'accès, règles de filtrage.

   </details>

[Solution complète](../tome-2-ccnp/2.35-architectures-cloud/SOLUTION.md)

### 2.36 · [Virtualisation du réseau : LISP et VXLAN](../tome-2-ccnp/2.36-lisp-vxlan/)

1. Que signifient EID et RLOC ?
   <details><summary>Réponse</summary>

   EID : l'identité d'une machine (son adresse dans le site). RLOC : l'adresse du routeur derrière lequel elle se trouve, routable dans l'*underlay*.

   </details>
2. Quels sont les rôles d'un ITR, d'un ETR, d'un Map-Server et d'un Map-Resolver ?
   <details><summary>Réponse</summary>

   L'ITR encapsule vers le RLOC de la destination ; l'ETR décapsule et enregistre ses EID ; le Map-Server reçoit les enregistrements ; le Map-Resolver reçoit les demandes des ITR.

   </details>
3. Quels ports UDP utilisent LISP et VXLAN ?
   <details><summary>Réponse</summary>

   LISP : 4341 (données) et 4342 (contrôle). VXLAN : 4789.

   </details>
4. Qu'est-ce qu'un VNI ? Un VTEP ?
   <details><summary>Réponse</summary>

   VNI : l'identifiant d'un segment VXLAN (24 bits). VTEP : l'équipement qui encapsule et décapsule (point d'extrémité du tunnel).

   </details>
5. Quel est le surcoût de VXLAN ? Que faut-il faire sur l'*underlay* ?
   <details><summary>Réponse</summary>

   50 octets (54 si l'*underlay* est étiqueté 802.1Q). Augmenter la MTU de l'*underlay* sur tout le chemin.

   </details>
6. Différence entre *flood and learn* et EVPN ?
   <details><summary>Réponse</summary>

   *Flood and learn* : apprentissage des adresses par inondation et observation du trafic. EVPN : plan de contrôle BGP qui distribue les adresses, ce qui supprime l'inondation inutile et accélère la convergence.

   </details>

[Solution complète](../tome-2-ccnp/2.36-lisp-vxlan/SOLUTION.md)

### 2.37 · [Python et Netmiko : inventaire, sauvegarde, déploiement et conformité](../tome-2-ccnp/2.37-python-netmiko/)

1. Pourquoi un environnement virtuel ?
   <details><summary>Réponse</summary>

   Pour isoler les bibliothèques et leurs versions de celles du système et des autres projets, et pouvoir reproduire l'environnement (`requirements.txt`).

   </details>
2. Liste, dictionnaire : quand utiliser l'un ou l'autre pour des données réseau ?
   <details><summary>Réponse</summary>

   Une liste pour une collection ordonnée d'éléments de même nature (les équipements, les voisins) ; un dictionnaire pour accéder à des valeurs par un nom (les attributs d'un équipement, les résultats par équipement).

   </details>
3. Pourquoi ne jamais mettre un mot de passe dans un script ?
   <details><summary>Réponse</summary>

   Il finit dans Git, dans les sauvegardes, dans l'historique : il est vite connu de tous et ne change jamais. Variables d'environnement, coffre-fort (Vault), ou saisie au lancement.

   </details>
4. Qu'est-ce que TextFSM ? Pourquoi structurer les sorties ?
   <details><summary>Réponse</summary>

   Une bibliothèque qui transforme une sortie texte en données à l'aide de modèles. Des données structurées se comparent, se filtrent et s'exportent ; du texte, il faut le relire.

   </details>
5. Comment éviter qu'un script de déploiement fasse des dégâts sur tout le parc ?
   <details><summary>Réponse</summary>

   Simulation par défaut, ciblage progressif (un équipement, puis un site), sauvegarde avant, modèles idempotents, vérifications automatiques après, et possibilité de retour arrière.

   </details>
6. Différence entre un outil avec et sans agent ?
   <details><summary>Réponse</summary>

   Avec agent, un logiciel tourne sur chaque élément géré ; sans agent, l'outil utilise les accès standard (SSH, API) depuis un poste central.

   </details>

[Solution complète](../tome-2-ccnp/2.37-python-netmiko/SOLUTION.md)

### 2.38 · [NETCONF, RESTCONF et YANG](../tome-2-ccnp/2.38-netconf-restconf-yang/)

1. Qu'est-ce que YANG ? Différence entre un modèle IETF et un modèle natif ?
   <details><summary>Réponse</summary>

   Un langage de modélisation de données (RFC 7950) : il décrit la structure, les types et les contraintes des données de configuration et d'état. IETF (et OpenConfig) : modèles communs à plusieurs fabricants ; natif : propre à un système, complet.

   </details>
2. Différences entre NETCONF et RESTCONF ?
   <details><summary>Réponse</summary>

   NETCONF : XML, SSH (830), opérations RPC, bases multiples (*candidate*), transactions, verrous. RESTCONF : HTTP (HTTPS), JSON ou XML, méthodes HTTP (CRUD), plus simple, sans transaction multiple.

   </details>
3. Qu'est-ce que la base *candidate* ?
   <details><summary>Réponse</summary>

   Un brouillon de configuration, modifiable sans effet, puis validé et appliqué d'un coup (`<commit>`).

   </details>
4. `PUT` ou `PATCH` : quelle différence ?
   <details><summary>Réponse</summary>

   `PUT` remplace toute la ressource ; `PATCH` modifie seulement les champs envoyés.

   </details>
5. Que signifient les codes 200, 201, 204, 400, 401, 403, 404 et 409 ?
   <details><summary>Réponse</summary>

   200 lu, 201 créé, 204 réussi sans contenu, 400 requête invalide, 401 non authentifié, 403 interdit, 404 introuvable, 409 conflit.

   </details>
6. Pourquoi les API structurées sont-elles préférables au *screen scraping* ?
   <details><summary>Réponse</summary>

   Les données sont typées et structurées selon un modèle publié : pas d'analyse de texte qui casse à chaque version, validation avant application, transactions.

   </details>

[Solution complète](../tome-2-ccnp/2.38-netconf-restconf-yang/SOLUTION.md)

### 2.39 · [Ansible pour le réseau : inventaire, coffre-fort, modules de ressources et idempotence](../tome-2-ccnp/2.39-ansible/)

1. Qu'est-ce qu'un inventaire, un *playbook*, une tâche, un module, un rôle ?
   <details><summary>Réponse</summary>

   Inventaire : la liste des équipements et leurs groupes. *Playbook* : un fichier YAML qui associe des groupes d'équipements à des tâches. Tâche : un appel de module avec ses paramètres. Module : le code qui réalise une action. Rôle : un ensemble réutilisable de tâches, de modèles et de variables.

   </details>
2. Pourquoi Ansible est-il dit « sans agent » ?
   <details><summary>Réponse</summary>

   Parce qu'il n'installe rien sur les équipements gérés : il s'y connecte avec les accès existants (SSH, API).

   </details>
3. Qu'est-ce que l'idempotence ?
   <details><summary>Réponse</summary>

   La propriété d'une opération qui donne le même résultat qu'on l'exécute une ou plusieurs fois.

   </details>
4. Différence entre `merged`, `replaced`, `overridden` et `deleted` dans un module de ressources ?
   <details><summary>Réponse</summary>

   `merged` : ajoute ou modifie sans rien retirer. `replaced` : remplace la configuration des éléments cités. `overridden` : la configuration devient exactement celle fournie, tout le reste est supprimé. `deleted` : supprime la configuration des éléments cités.

   </details>
5. Comment protéger les mots de passe dans un projet Ansible ?
   <details><summary>Réponse</summary>

   Ansible Vault (ou un coffre-fort externe comme HashiCorp Vault), des variables préfixées, jamais de secret en clair dans Git.

   </details>
6. Comment tester un *playbook* sans risque ?
   <details><summary>Réponse</summary>

   `--check --diff`, `--limit` sur un équipement de test, un lab (EVE-NG), puis une montée progressive ; et des vérifications automatiques après chaque exécution.

   </details>

[Solution complète](../tome-2-ccnp/2.39-ansible/SOLUTION.md)

### 2.40 · [Automatisation embarquée : EEM, Guest Shell et télémétrie](../tome-2-ccnp/2.40-eem-guestshell-telemetrie/)

1. Qu'est-ce qu'EEM ? Cite trois types d'événements et trois types d'actions.
   <details><summary>Réponse</summary>

   Un moteur d'automatisation intégré à IOS. Événements : message Syslog, minuterie (cron, compte à rebours), commande tapée, objet suivi, compteur, SNMP, interface. Actions : commandes CLI, message Syslog, courriel, variables, conditions et boucles, lancement d'un script.

   </details>
2. Comment bloquer une commande avec EEM ?
   <details><summary>Réponse</summary>

   Un événement `cli pattern` en `sync yes`, et `set _exit_status "0"`.

   </details>
3. Qu'est-ce que le Guest Shell ? Que peut faire un script qui y tourne ?
   <details><summary>Réponse</summary>

   Un conteneur Linux intégré à IOS-XE (IOx), avec Python et un module qui exécute des commandes IOS. Un script peut collecter, analyser, configurer, et être appelé par EEM.

   </details>
4. Différence entre télémétrie *dial-in* et *dial-out* ?
   <details><summary>Réponse</summary>

   *Dial-in* : le collecteur se connecte à l'équipement et s'abonne (NETCONF, gNMI). *Dial-out* : l'abonnement est configuré sur l'équipement, qui se connecte au collecteur.

   </details>
5. Pourquoi la télémétrie remplace-t-elle progressivement SNMP ?
   <details><summary>Réponse</summary>

   Plus fréquente, plus complète (YANG), plus efficace, et adaptée à l'analyse automatique et aux pics courts.

   </details>
6. Quels risques avec l'automatisation embarquée (boucles, charge, traçabilité) ?
   <details><summary>Réponse</summary>

   Une applet qui déclenche l'événement qui la déclenche (boucle), une collecte trop fréquente qui charge le processeur, et des actions automatiques que personne ne retrouve : il faut documenter, journaliser chaque action et limiter les applets aux cas utiles.

   </details>

[Solution complète](../tome-2-ccnp/2.40-eem-guestshell-telemetrie/SOLUTION.md)

## Tome 3 · CCIE et au-delà

### 3.01 · [ASAv : interfaces, niveaux de sécurité, NAT et politiques](../tome-3-ccie/3.01-asav-nat-politiques/)

1. Que signifient les niveaux de sécurité ? Que se passe-t-il entre deux interfaces de même niveau ?
   <details><summary>Réponse</summary>

   Un niveau de 0 (le moins fiable) à 100 (le plus fiable) par interface. Sans ACL, le trafic va librement d'un niveau élevé vers un niveau bas, pas l'inverse. Entre deux interfaces de même niveau, tout est refusé, sauf avec `same-security-traffic permit inter-interface`.

   </details>
2. Différence entre *object NAT* et *twice NAT* ? Dans quel ordre l'ASA évalue-t-il la NAT ?
   <details><summary>Réponse</summary>

   *Object NAT* : définie dans un objet réseau, ne considère que la source, triée automatiquement. *Twice NAT* : manuelle, peut traduire la source **et** la destination, ou dépendre de la destination, et s'évalue dans l'ordre écrit. Ordre : section 1 (manuelle), section 2 (objet), section 3 (manuelle `after-auto`).

   </details>
3. Pourquoi les ACL d'un ASA utilisent-elles les adresses réelles ?
   <details><summary>Réponse</summary>

   Parce que la traduction de destination a lieu avant l'ACL (depuis 8.3) : la règle reste vraie quelle que soit l'adresse publique.

   </details>
4. Pourquoi un *ping* sortant échoue-t-il sur un ASA neuf ?
   <details><summary>Réponse</summary>

   Parce qu'ICMP n'est pas inspecté par défaut : la réponse n'est rattachée à aucune connexion et l'interface `outside` (niveau 0) la refuse.

   </details>
5. Qu'est-ce que `packet-tracer` apporte au dépannage ?
   <details><summary>Réponse</summary>

   Une simulation complète et explicite : la phase et la règle qui autorisent ou bloquent, sans générer de vrai trafic.

   </details>
6. Mode routé ou transparent : quand choisir lequel ?
   <details><summary>Réponse</summary>

   Routé : le cas général, avec NAT et routage. Transparent : insérer un filtrage sans changer l'adressage, ou filtrer du trafic non IP.

   </details>

[Solution complète](../tome-3-ccie/3.01-asav-nat-politiques/SOLUTION.md)

### 3.02 · [ASAv : VPN site à site IKEv2 et haute disponibilité (failover)](../tome-3-ccie/3.02-asav-vpn-ha/)

1. Pourquoi faut-il une exemption de NAT pour un VPN sur un ASA ?
   <details><summary>Réponse</summary>

   Parce que la NAT s'applique avant la sélection de la *crypto map* : sans exemption, le trafic est traduit et ne correspond plus à l'ACL de chiffrement.

   </details>
2. Que fait `sysopt connection permit-vpn` ?
   <details><summary>Réponse</summary>

   Il fait contourner l'ACL d'entrée de l'interface par le trafic déchiffré d'un VPN. Pratique, mais tout ce qui arrive par le tunnel est accepté, sauf filtre VPN.

   </details>
3. *Crypto map* ou VTI sur un ASA : avantages de chacune ?
   <details><summary>Réponse</summary>

   *Crypto map* : interopérabilité maximale, VPN par politique. VTI : VPN par routage, protocoles de routage dans le tunnel, configuration plus lisible ; sur ASA depuis la version 9.7.

   </details>
4. Que réplique le lien d'état d'un failover ? Qu'est-ce qui n'est **pas** répliqué ?
   <details><summary>Réponse</summary>

   Les connexions (TCP, UDP), les traductions NAT, les SA IKE et IPsec, la table ARP, etc. Les connexions de l'ASA lui-même (SSH vers l'ASA, par exemple) ou certaines inspections ne sont pas toutes répliquées.

   </details>
5. Pourquoi le primaire ne reprend-il pas la main après une panne ?
   <details><summary>Réponse</summary>

   Pas de préemption en actif/en attente : une bascule de retour causerait une seconde coupure.

   </details>
6. Failover actif/en attente, actif/actif ou *clustering* : quelles différences ?
   <details><summary>Réponse</summary>

   Actif/en attente : une unité travaille, l'autre attend. Actif/actif : chaque unité est active pour un groupe de contextes (mode multiple obligatoire). *Clustering* : jusqu'à 16 unités qui partagent la charge comme un seul équipement logique.

   </details>

[Solution complète](../tome-3-ccie/3.02-asav-vpn-ha/SOLUTION.md)

### 3.03 · [FortiGate : politiques, NAT, publication et VPN IPsec vers IOS-XE](../tome-3-ccie/3.03-fortigate-politiques-vpn/)

1. Que fait un FortiGate d'un flux qu'aucune politique n'autorise ? Comment le prouver ?
   <details><summary>Réponse</summary>

   Il le refuse par la politique implicite 0. `diagnose debug flow` affiche `Denied by forward policy check (policy 0)`.

   </details>
2. Où se configure la NAT de sortie sur un FortiGate ? Et sur un ASA ?
   <details><summary>Réponse</summary>

   Sur un FortiGate, dans la politique (`set nat enable`, avec un *IP pool* éventuel) ou dans la table de NAT centralisée. Sur un ASA, dans des règles NAT indépendantes des ACL.

   </details>
3. Qu'est-ce qu'une VIP ? Faut-il utiliser l'adresse publique ou privée dans la politique ?
   <details><summary>Réponse</summary>

   Une traduction de destination (statique ou par port). La politique désigne l'objet VIP ; l'adresse privée n'apparaît que dans la VIP.

   </details>
4. VPN par politique ou par routage : lequel choisir sur un FortiGate, et pourquoi ?
   <details><summary>Réponse</summary>

   Par routage (`phase1-interface`) : interface de tunnel, routage statique ou dynamique, politiques lisibles, redondance possible. Le VPN par politique est un héritage, qui ne se configure plus qu'en CLI dans FortiOS 7.6.

   </details>
5. À quoi sert une route *blackhole* vers les réseaux du VPN ?
   <details><summary>Réponse</summary>

   À empêcher le trafic destiné au VPN de suivre la route par défaut, en clair, quand le tunnel est absent, et d'y créer des sessions qui resteraient sur la mauvaise sortie.

   </details>
6. Comment dépanner un tunnel qui ne monte pas entre un FortiGate et un routeur Cisco ?
   <details><summary>Réponse</summary>

   Vérifier que les paramètres correspondent (version IKE, algorithmes, groupe DH, clé, identités, sélecteurs), puis lire les deux côtés : `diagnose vpn ike log filter rem-addr4 <pair>` et `diagnose debug application ike -1` sur le FortiGate, `debug crypto ikev2` sur le Cisco ; enfin `diagnose debug flow` pour le trafic, une fois le tunnel monté.

   </details>

[Solution complète](../tome-3-ccie/3.03-fortigate-politiques-vpn/SOLUTION.md)

### 3.04 · [FortiGate : SD-WAN à deux opérateurs et profils de sécurité](../tome-3-ccie/3.04-fortigate-sdwan-profils/)

1. Qu'est-ce qu'une zone SD-WAN, un membre, une mesure SLA, une règle ?
   <details><summary>Réponse</summary>

   Zone : groupe logique de liens (cible des politiques et des routes) ; membre : une interface avec sa passerelle ; mesure SLA : sondes vers des cibles et seuils de qualité ; règle : quel trafic, quels membres, selon quel critère.

   </details>
2. Que fait la règle implicite quand aucune règle ne correspond ?
   <details><summary>Réponse</summary>

   Elle répartit la charge entre les membres (par défaut selon l'adresse source), sans tenir compte de la qualité.

   </details>
3. Différence entre les modes *manual*, *best quality*, *lowest cost (SLA)* et *maximize bandwidth* ?
   <details><summary>Réponse</summary>

   *Manual* : le premier membre vivant de la liste ; *best quality* : le meilleur selon un critère (latence, gigue, pertes) ; *lowest cost (SLA)* : le premier (ou le moins coûteux) qui respecte le SLA ; *maximize bandwidth* : répartition entre tous les membres qui respectent le SLA.

   </details>
4. Mode flux ou mode proxy pour l'antivirus : avantages et limites ?
   <details><summary>Réponse</summary>

   Flux : rapide et économe, analyse à la volée. Proxy : reconstitue les fichiers, plus complet (archives, contenus partiels), plus coûteux.

   </details>
5. Pourquoi le trafic HTTPS échappe-t-il à l'antivirus sans inspection approfondie ?
   <details><summary>Réponse</summary>

   Parce que le contenu est chiffré entre le poste et le serveur : sans le déchiffrer (et donc sans une autorité approuvée par les postes), le pare-feu ne voit que l'enveloppe.

   </details>
6. Quels services de sécurité dépendent d'un abonnement FortiGuard ?
   <details><summary>Réponse</summary>

   Mises à jour des signatures (antivirus, IPS, applications), filtrage web et DNS par catégories, réputation et *Internet Services*, *sandbox*, services de géolocalisation à jour.

   </details>

[Solution complète](../tome-3-ccie/3.04-fortigate-sdwan-profils/SOLUTION.md)

### 3.05 · [Interopérabilité : IPsec et BGP entre Cisco, FortiGate et VyOS](../tome-3-ccie/3.05-interop-ipsec-bgp/)

1. Quels paramètres faut-il aligner pour monter IPsec entre deux constructeurs ?
   <details><summary>Réponse</summary>

   Version IKE, authentification et identités, une proposition commune en IKE et en ESP, PFS, sélecteurs ; ensuite MTU et NAT-T.

   </details>
2. VPN par politique ou par routage : pourquoi préférer le second en multi-constructeur ?
   <details><summary>Réponse</summary>

   Les sélecteurs se réduisent à `0.0.0.0/0` : plus de listes de réseaux à faire correspondre exactement d'un constructeur à l'autre, et le routage (statique ou dynamique) décide de ce qui entre dans le tunnel.

   </details>
3. Qu'est-ce que la PFS, et quel symptôme donne un désaccord sur ce point ?
   <details><summary>Réponse</summary>

   *Perfect Forward Secrecy* : un nouvel échange Diffie-Hellman pour chaque SA ESP, pour qu'une clé compromise ne permette pas de déchiffrer les autres. En désaccord, l'IKE monte mais pas l'ESP.

   </details>
4. Pourquoi ajuster la MSS dans un tunnel ?
   <details><summary>Réponse</summary>

   Le chiffrement ajoute des en-têtes : sans ajustement, un segment TCP plein (1 460 octets) dépasse la MTU du tunnel, et si ICMP est filtré quelque part, la découverte de la MTU échoue (sessions qui se figent).

   </details>
5. Comment éviter les boucles de routage quand on fait tourner un protocole dans un tunnel dont l'extrémité est apprise par ce même protocole ?
   <details><summary>Réponse</summary>

   Ne jamais apprendre l'adresse de l'extrémité du tunnel par le protocole qui tourne dans ce tunnel (route statique ou routage de l'underlay séparé, filtres), sinon on obtient une récursion qui fait tomber le tunnel.

   </details>

[Solution complète](../tome-3-ccie/3.05-interop-ipsec-bgp/SOLUTION.md)

### 3.06 · [NX-OS : prise en main et vPC](../tome-3-ccie/3.06-nxos-vpc/)

1. Rôle du *peer-link* et du *peer-keepalive* ? Pourquoi ne pas les mettre sur les mêmes liens ?
   <details><summary>Réponse</summary>

   Le *peer-link* synchronise les tables (MAC, ARP, IGMP) et transporte le trafic des orphelins et des pannes ; le *keepalive* vérifie que l'autre est vivant quand le *peer-link* tombe. Sur les mêmes liens, une coupure ferait perdre les deux à la fois : chaque Nexus se croirait seul (*dual-active*).

   </details>
2. Que se passe-t-il quand le *peer-link* tombe ? Et quand les deux liens tombent ?
   <details><summary>Réponse</summary>

   *Peer-link* seul : le secondaire suspend ses vPC et ses SVI. *Peer-link* et *keepalive* : chacun se croit seul et reste actif, risque de double actif ; à éviter par la conception (chemins physiques séparés).

   </details>
3. Différence entre une incohérence de type 1 et de type 2 ?
   <details><summary>Réponse</summary>

   Type 1 : suspension du vPC (ou de tous). Type 2 : le vPC reste, seuls les éléments incohérents (VLAN) sont suspendus.

   </details>
4. Qu'est-ce qu'un port orphelin ?
   <details><summary>Réponse</summary>

   Un port d'un seul Nexus portant un VLAN du vPC, sans lien vers l'autre Nexus.

   </details>
5. Pourquoi les deux Nexus routent-ils pour l'adresse HSRP en vPC ?
   <details><summary>Réponse</summary>

   Parce que chaque Nexus reçoit une partie des trames des serveurs : la MAC virtuelle HSRP est traitée localement par les deux, pour éviter de faire passer le trafic par le *peer-link*.

   </details>
6. Que font `peer-gateway`, `peer-switch` et `auto-recovery` ?
   <details><summary>Réponse</summary>

   `peer-gateway` : chaque Nexus route aussi pour la MAC réelle de l'autre. `peer-switch` : les deux Nexus forment une seule racine spanning tree. `auto-recovery` : un Nexus seul après redémarrage lève ses vPC sans attendre son pair.

   </details>

[Solution complète](../tome-3-ccie/3.06-nxos-vpc/SOLUTION.md)

### 3.07 · [NX-OS : fabric spine-leaf, OSPF, BFD et BGP en bordure](../tome-3-ccie/3.07-nxos-ospf-bgp/)

1. Qu'est-ce qu'une architecture spine-leaf ? Pourquoi pas de lien entre spines ?
   <details><summary>Réponse</summary>

   Une topologie de Clos à deux étages : chaque leaf est relié à chaque spine. Un lien entre spines ne servirait à rien (aucun chemin leaf-leaf ne l'emprunte) et créerait des chemins de longueurs différentes.

   </details>
2. Pourquoi des liens `/31`, et pourquoi le type de réseau OSPF *point-to-point* ?
   <details><summary>Réponse</summary>

   `/31` économise les adresses ; *point-to-point* supprime l'élection du DR et accélère l'adjacence.

   </details>
3. Pourquoi augmenter la MTU de l'underlay avant de déployer VXLAN ?
   <details><summary>Réponse</summary>

   Parce que l'encapsulation VXLAN ajoute 50 octets : les trames de 1 500 octets des serveurs doivent passer sans fragmentation.

   </details>
4. Comment l'ECMP répartit-il le trafic ? Que veut dire « par flux » ?
   <details><summary>Réponse</summary>

   Par un calcul (*hash*) sur les adresses et les ports : tous les paquets d'un flux suivent le même chemin, des flux différents se répartissent entre les chemins.

   </details>
5. OSPF ou eBGP comme underlay : critères de choix ?
   <details><summary>Réponse</summary>

   Taille de la fabric, compétences de l'équipe, besoin de politique et de domaines de panne (eBGP), simplicité et rapidité (OSPF, IS-IS).

   </details>
6. Qu'est-ce qu'un leaf de bordure ?
   <details><summary>Réponse</summary>

   Le leaf qui raccorde la fabric à l'extérieur (routeurs, pare-feu, WAN) : c'est là que se font la politique de routage externe et souvent la sécurité.

   </details>

[Solution complète](../tome-3-ccie/3.07-nxos-ospf-bgp/SOLUTION.md)

### 3.08 · [VXLAN en flood and learn : multicast et réplication à la source](../tome-3-ccie/3.08-vxlan-flood-learn/)

1. Qu'est-ce qu'un VTEP ? Et un VNI ?
   <details><summary>Réponse</summary>

   Un VTEP encapsule et désencapsule VXLAN (ici l'interface `nve1` d'un leaf, avec une adresse source). Le VNI (24 bits) identifie le segment de niveau 2 transporté, comme un VLAN, mais avec 16 millions de valeurs.

   </details>
2. Quel est le surcoût de VXLAN, et quelle conséquence sur la MTU ?
   <details><summary>Réponse</summary>

   50 octets : la MTU de l'underlay doit les absorber (on prend 9216).

   </details>
3. Comment le trafic BUM est-il transporté ? Avantages du multicast et de la réplication à la source ?
   <details><summary>Réponse</summary>

   Multicast : une copie par lien, efficace, mais il faut PIM dans l'underlay. Réplication à la source : underlay unicast simple, mais N copies au départ.

   </details>
4. Comment un VTEP apprend-il les MAC distantes en *flood and learn* ?
   <details><summary>Réponse</summary>

   Comme un switch : il observe l'adresse MAC source des trames désencapsulées et l'associe à l'adresse IP du VTEP qui les a envoyées.

   </details>
5. Pourquoi le port UDP source de VXLAN varie-t-il ?
   <details><summary>Réponse</summary>

   Pour donner de l'entropie à l'ECMP de l'underlay, qui ne voit que l'en-tête externe.

   </details>
6. Qu'est-ce qu'un RP *anycast* ?
   <details><summary>Réponse</summary>

   La même adresse de RP portée par plusieurs routeurs, qui synchronisent les sources : redondance et proximité.

   </details>

[Solution complète](../tome-3-ccie/3.08-vxlan-flood-learn/SOLUTION.md)

### 3.09 · [VXLAN BGP EVPN : routes de type 2, 3 et 5, passerelle anycast](../tome-3-ccie/3.09-vxlan-bgp-evpn/)

1. Que transporte une route EVPN de type 2 ? De type 3 ? De type 5 ?
   <details><summary>Réponse</summary>

   Type 2 : une MAC, éventuellement avec son IP, derrière un VTEP. Type 3 : un VTEP intéressé par un VNI (liste de réplication du BUM). Type 5 : un préfixe IP dans une VRF.

   </details>
2. Pourquoi les spines n'ont-ils pas besoin d'être des VTEP ?
   <details><summary>Réponse</summary>

   Ils ne font que transporter de l'IP et refléter des routes BGP ; l'encapsulation n'a lieu que sur les leaves.

   </details>
3. Qu'est-ce qu'une passerelle *anycast* distribuée, et pourquoi la même MAC partout ?
   <details><summary>Réponse</summary>

   La même adresse IP et la même MAC de passerelle sur tous les leaves : chaque serveur route depuis son leaf, et peut changer de leaf sans changer de passerelle.

   </details>
4. Différence entre routage symétrique et asymétrique ?
   <details><summary>Réponse</summary>

   Asymétrique : un seul routage, au départ ; tous les VLAN partout. Symétrique : routage au départ et à l'arrivée par une L3VNI ; chaque leaf ne porte que ses VLAN.

   </details>
5. À quoi servent la L3VNI et l'attribut *Router MAC* ?
   <details><summary>Réponse</summary>

   La L3VNI identifie la VRF dans l'encapsulation du trafic routé ; le *Router MAC* donne l'adresse MAC de destination à mettre dans la trame interne pour le leaf distant.

   </details>
6. Comment fonctionne la suppression d'ARP ?
   <details><summary>Réponse</summary>

   Le leaf apprend les couples IP/MAC des serveurs (locaux et routes de type 2) et répond lui-même aux requêtes ARP, au lieu de les inonder.

   </details>

[Solution complète](../tome-3-ccie/3.09-vxlan-bgp-evpn/SOLUTION.md)

### 3.10 · [Fabric VXLAN EVPN multi-locataire : VRF, routes de type 5 et leaf de bordure](../tome-3-ccie/3.10-fabric-multi-locataire/)

1. Combien de L3VNI faut-il, et pourquoi une par VRF ?
   <details><summary>Réponse</summary>

   Une par VRF : elle identifie la VRF dans l'encapsulation du trafic routé entre leaves.

   </details>
2. Différence entre une route EVPN de type 2 et de type 5 ?
   <details><summary>Réponse</summary>

   Type 2 : une machine (MAC, IP) dans un segment de niveau 2. Type 5 : un préfixe IP dans une VRF.

   </details>
3. Qu'est-ce que le VRF-Lite sur un leaf de bordure ?
   <details><summary>Réponse</summary>

   Le raccordement de chaque VRF à un équipement externe par une interface (ou sous-interface) et une session de routage dédiées, sans MPLS ni VXLAN au-delà de la fabric.

   </details>
4. Pourquoi deux locataires d'une même fabric ne se voient-ils pas ?
   <details><summary>Réponse</summary>

   Chaque VRF a ses propres *route-targets* et sa L3VNI : ni les routes, ni le trafic ne se mélangent.

   </details>
5. Comment les faire communiquer de façon contrôlée ?
   <details><summary>Réponse</summary>

   Par un routeur de fusion ou un pare-feu, raccordé à chaque VRF ; ou, pour des services communs, par une fuite de routes ciblée.

   </details>
6. Pourquoi filtrer les `/32` vers l'extérieur ?
   <details><summary>Réponse</summary>

   Pour ne pas exporter une route par serveur, ni l'instabilité de leurs mouvements, et pour ne publier que des préfixes stables.

   </details>

[Solution complète](../tome-3-ccie/3.10-fabric-multi-locataire/SOLUTION.md)

### 3.11 · [SD-WAN Cisco : contrôleurs, autorité de certification et plan de contrôle](../tome-3-ccie/3.11-sdwan-controleurs/)

1. Rôles du Manager, du Validator et du Controller ?
   <details><summary>Réponse</summary>

   Manager : administration, modèles, politiques, supervision. Validator : authentification et orchestration initiale, traversée de NAT. Controller : plan de contrôle OMP et politiques centralisées.

   </details>
2. Pourquoi le Validator doit-il être joignable par tous, souvent avec une adresse publique ?
   <details><summary>Réponse</summary>

   Parce que c'est la seule adresse que tout routeur connaît au démarrage : il faut qu'il la joigne depuis n'importe quel transport, Internet compris.

   </details>
3. Qu'est-ce que le VPN 0 ? Le VPN 512 ?
   <details><summary>Réponse</summary>

   VPN 0 : transport et contrôle. VPN 512 : gestion hors bande.

   </details>
4. Comment un contrôleur prouve-t-il son identité ? Qu'est-ce qui doit être identique partout ?
   <details><summary>Réponse</summary>

   Par un certificat signé par une autorité de confiance commune ; l'organisation (sujet du certificat) et la racine doivent être identiques partout, et le numéro de série figurer dans la liste autorisée.

   </details>
5. Comment dépanner une connexion de contrôle qui ne monte pas ?
   <details><summary>Réponse</summary>

   `show control connections-history` (codes d'erreur local et distant), `show control local-properties`, horloge, organisation, joignabilité UDP du Validator, liste des numéros de série.

   </details>
6. Pourquoi l'heure est-elle critique ?
   <details><summary>Réponse</summary>

   Parce que la vérification d'un certificat compare sa période de validité à l'heure locale.

   </details>

[Solution complète](../tome-3-ccie/3.11-sdwan-controleurs/SOLUTION.md)

### 3.12 · [SD-WAN Cisco : raccordement des WAN Edges (Catalyst 8000V)](../tome-3-ccie/3.12-sdwan-wan-edges/)

1. Pourquoi un routeur doit-il figurer dans une liste autorisée avant de rejoindre le SD-WAN ?
   <details><summary>Réponse</summary>

   Pour qu'un routeur volé, cloné ou inconnu ne puisse pas rejoindre le réseau : l'identité (châssis, certificat) est vérifiée par le Validator contre une liste signée.

   </details>
2. Qu'est-ce qu'un TLOC ? Qu'est-ce qui le compose ?
   <details><summary>Réponse</summary>

   L'extrémité d'un transport : `system-ip`, couleur et encapsulation ; il porte les adresses privée et publique de l'interface.

   </details>
3. À quoi sert une couleur, et que fait `restrict` ?
   <details><summary>Réponse</summary>

   Une couleur nomme un transport et indique s'il est public ou privé ; `restrict` interdit les tunnels vers les TLOC d'autres couleurs.

   </details>
4. Combien de sessions BFD dans un maillage complet de N sites à deux transports ?
   <details><summary>Réponse</summary>

   Pour deux couleurs restreintes : 2 × N × (N − 1) / 2 sessions, soit N × (N − 1).

   </details>
5. Que transporte OMP ?
   <details><summary>Réponse</summary>

   Les routes des VPN de service, les TLOC, les routes de services (pare-feu…), les clés de chiffrement et les politiques.

   </details>
6. Mode CLI ou mode géré : quelles conséquences pour l'exploitation ?
   <details><summary>Réponse</summary>

   CLI : souple, mais chaque routeur dérive. Géré : configuration centralisée et homogène, mais toute modification passe par SD-WAN Manager.

   </details>

[Solution complète](../tome-3-ccie/3.12-sdwan-wan-edges/SOLUTION.md)

### 3.13 · [SD-WAN Cisco : politiques centralisées (contrôle, données, routage applicatif)](../tome-3-ccie/3.13-sdwan-politiques/)

1. Différence entre politique de contrôle et politique de données ?
   <details><summary>Réponse</summary>

   Contrôle : modifie les routes et TLOC distribués par le Controller (donc les chemins possibles). Données : agit sur les paquets eux-mêmes (filtrer, choisir un TLOC, marquer, rediriger).

   </details>
2. Pourquoi une politique de contrôle centralisée s'applique-t-elle en `in` ou `out` sur le Controller ?
   <details><summary>Réponse</summary>

   Parce qu'elle s'applique aux échanges OMP entre le Controller et les sites : en entrée (ce qu'il reçoit) ou en sortie (ce qu'il envoie à certains sites).

   </details>
3. Que mesure BFD, et comment l'AAR s'en sert-il ?
   <details><summary>Réponse</summary>

   Disponibilité, pertes, latence et gigue de chaque tunnel ; l'AAR compare ces mesures aux classes de SLA pour choisir le tunnel de chaque flux.

   </details>
4. Que fait l'AAR quand aucun transport ne respecte le SLA ?
   <details><summary>Réponse</summary>

   Il continue d'acheminer le trafic par les chemins disponibles, ou par la couleur de secours prévue.

   </details>
5. Où s'exécutent les politiques de données centralisées ?
   <details><summary>Réponse</summary>

   Sur les routeurs : le Controller ne fait que les distribuer.

   </details>
6. Qu'est-ce qu'une politique localisée ?
   <details><summary>Réponse</summary>

   Une politique propre à un routeur (QoS, ACL, filtrage local), envoyée par son modèle et non par le Controller.

   </details>

[Solution complète](../tome-3-ccie/3.13-sdwan-politiques/SOLUTION.md)

### 3.14 · [SD-WAN Cisco : groupes de configuration, accès Internet local et QoS](../tome-3-ccie/3.14-sdwan-config-groups-dia-qos/)

1. Modèles de fonctions, modèles d'équipement, groupes de configuration : quelles différences ?
   <details><summary>Réponse</summary>

   Modèles de fonctions : un bloc de configuration réutilisable ; modèle d'équipement : l'assemblage de ces blocs pour un type de routeur. Groupes de configuration : le modèle plus récent, organisé par profils (système, transport, service) et par type de site, avec un assistant et des variables, sans lien à un modèle de matériel précis.

   </details>
2. Qu'est-ce qu'une variable d'équipement, et pourquoi en limiter le nombre ?
   <details><summary>Réponse</summary>

   Une valeur propre à un routeur, saisie au déploiement ; chaque variable est une source d'erreur et un champ à documenter.

   </details>
3. Comment fonctionne l'accès Internet direct sur un routeur SD-WAN ?
   <details><summary>Réponse</summary>

   Une route du VPN de service vers le VPN 0, et la NAT (PAT) sur l'interface de transport ; le trafic vers les sites garde ses routes OMP plus précises.

   </details>
4. Que deviennent les marquages DSCP dans les tunnels IPsec du SD-WAN ?
   <details><summary>Réponse</summary>

   Le DSCP est recopié par défaut dans l'en-tête externe, et peut être réécrit par une règle.

   </details>
5. Pourquoi lisser l'interface WAN d'une agence ?
   <details><summary>Réponse</summary>

   Pour que la congestion se produise sur le routeur, où l'on contrôle les files, et non chez l'opérateur.

   </details>
6. Qu'est-ce qu'une dérive de configuration, et comment SD-WAN Manager la traite-t-il ?
   <details><summary>Réponse</summary>

   Une différence entre la configuration réelle et celle de SD-WAN Manager ; elle est signalée, et écrasée au prochain déploiement.

   </details>

[Solution complète](../tome-3-ccie/3.14-sdwan-config-groups-dia-qos/SOLUTION.md)

### 3.15 · [Cœur MPLS de TransitNet : IS-IS et LDP entre IOS XR et IOS-XE](../tome-3-ccie/3.15-mpls-isis-ldp/)

1. Qu'est-ce qu'un NET, et que contient-il ?
   <details><summary>Réponse</summary>

   L'adresse NSAP du routeur : zone (ici `49.0001`), *System-ID* unique sur 6 octets, et sélecteur `00`.

   </details>
2. Différence entre niveau 1 et niveau 2 en IS-IS ?
   <details><summary>Réponse</summary>

   Le niveau 1 est le routage dans une zone ; le niveau 2 relie les zones (le *backbone*). Un routeur L1 sort de sa zone par le routeur L1-2 le plus proche (bit ATT).

   </details>
3. Pourquoi IS-IS ne dépend-il pas d'IP pour fonctionner ?
   <details><summary>Réponse</summary>

   Il est transporté directement dans des trames de couche 2 (CLNS) : il ne dépend ni d'IP ni de l'adressage.

   </details>
4. Qu'est-ce que le PHP, et à quoi sert-il ?
   <details><summary>Réponse</summary>

   *Penultimate Hop Popping* : l'avant-dernier routeur retire l'étiquette, le PE de sortie n'a qu'une recherche à faire.

   </details>
5. Pourquoi la synchronisation LDP-IGP ?
   <details><summary>Réponse</summary>

   Pour qu'un lien ne transporte pas de trafic tant que LDP n'y a pas échangé ses étiquettes, sinon trou noir MPLS.

   </details>
6. Différence entre une étiquette `implicit-null` et `explicit-null` ?
   <details><summary>Réponse</summary>

   `implicit-null` (3) : l'étiquette est retirée par l'avant-dernier saut. `explicit-null` (0) : une étiquette 0 est gardée jusqu'au PE, pour conserver les bits EXP (QoS).

   </details>
7. Comment un routeur choisit-il son *router-id* LDP, et pourquoi le forcer ?
   <details><summary>Réponse</summary>

   Par défaut, la plus haute loopback (ou interface) au démarrage de LDP ; on le force sur la loopback annoncée par l'IGP, pour que l'adresse de transport soit joignable et stable.

   </details>

[Solution complète](../tome-3-ccie/3.15-mpls-isis-ldp/SOLUTION.md)

### 3.16 · [MPLS L3VPN : TransitNet ouvre ses services](../tome-3-ccie/3.16-mpls-l3vpn/)

1. Différence entre RD et RT ?
   <details><summary>Réponse</summary>

   RD : rend une route unique dans MP-BGP (pas de politique). RT : communauté étendue qui décide de l'import et de l'export entre VRF.

   </details>
2. Pourquoi deux étiquettes dans un L3VPN ?
   <details><summary>Réponse</summary>

   L'étiquette de transport (LDP) mène au PE de sortie ; l'étiquette VPN identifie la VRF ou le *next-hop* client sur ce PE.

   </details>
3. Pourquoi les P n'ont-ils pas besoin de connaître les routes des clients ?
   <details><summary>Réponse</summary>

   Ils commutent sur l'étiquette de transport, qui ne désigne que le PE de sortie.

   </details>
4. Que fait `as-override`, et quand faut-il `allowas-in` à la place ?
   <details><summary>Réponse</summary>

   `as-override` (côté PE) remplace l'AS du client par celui de l'opérateur ; `allowas-in` (côté CE) accepte son propre AS dans le chemin, quand l'opérateur ne fait pas d'`as-override`.

   </details>
5. Comment éviter une boucle quand un site OSPF est raccordé à deux PE ?
   <details><summary>Réponse</summary>

   Le bit DN (*down*) et le *domain-id* (OSPF), ou le *Site of Origin* (BGP), empêchent qu'une route revienne dans le cœur par un autre PE.

   </details>
6. Que se passe-t-il si le LSP vers le PE de sortie est cassé ?
   <details><summary>Réponse</summary>

   Le PE d'entrée n'a plus d'étiquette de transport : les paquets arrivent sur le PE de sortie sans étiquette VPN, ou n'y arrivent pas. Le VPN tombe alors que le routage IP du cœur fonctionne.

   </details>

[Solution complète](../tome-3-ccie/3.16-mpls-l3vpn/SOLUTION.md)

### 3.17 · [L3VPN avancé : hub and spoke, extranet et Internet en VRF](../tome-3-ccie/3.17-l3vpn-avance/)

1. Comment construire un *hub and spoke* avec des RT ? Pourquoi deux VRF sur le PE du hub ?
   <details><summary>Réponse</summary>

   Les spokes exportent un RT que seul le hub importe, et importent un RT que seul le hub exporte. Deux VRF sur le PE du hub : une qui reçoit les routes des spokes pour les donner au CE du hub, une qui reçoit les routes renvoyées par ce CE pour les exporter vers les spokes.

   </details>
2. Pourquoi `allowas-in` sur le PE du hub ?
   <details><summary>Réponse</summary>

   Le CE du hub renvoie des routes qui portent déjà l'AS de l'opérateur dans leur chemin.

   </details>
3. Qu'est-ce qu'un extranet, et quel est son principal piège ?
   <details><summary>Réponse</summary>

   Un VPN dont certaines routes sont partagées avec un autre VPN. Le piège : les adresses qui se chevauchent, et un partage trop large (tout un VPN au lieu de quelques préfixes).

   </details>
4. Différence entre `import map` et `export map` ?
   <details><summary>Réponse</summary>

   `import map` filtre (ou modifie) les routes importées dans la VRF ; `export map` modifie les routes exportées, typiquement pour leur ajouter un RT.

   </details>
5. Quelles façons de donner Internet à un client L3VPN connais-tu ?
   <details><summary>Réponse</summary>

   Route par défaut importée d'une VRF Internet, route statique vers la table globale (`global`), sous-interface ou session dédiée en table globale, ou passage par un site central du client.

   </details>
6. Pourquoi mettre la table Internet d'un opérateur dans une VRF ?
   <details><summary>Réponse</summary>

   Isoler le cœur et les clients d'Internet, et contrôler précisément qui reçoit quoi par les RT.

   </details>

[Solution complète](../tome-3-ccie/3.17-l3vpn-avance/SOLUTION.md)

### 3.18 · [L2VPN : VPWS par LDP et EVPN VPWS entre IOS XR et IOS-XE](../tome-3-ccie/3.18-l2vpn-vpws-evpn/)

1. Qu'est-ce qu'un *pseudowire* et comment est-il signalé par LDP ?
   <details><summary>Réponse</summary>

   Un circuit virtuel point à point qui transporte les trames d'un port (ou d'un VLAN) à travers MPLS ; les deux PE échangent l'étiquette du circuit par une session LDP ciblée, avec le même identifiant (`pw-id`).

   </details>
2. Pourquoi deux étiquettes pour une trame transportée en VPWS ?
   <details><summary>Réponse</summary>

   L'étiquette de transport mène au PE d'en face ; l'étiquette du circuit lui dit à quel port remettre la trame.

   </details>
3. Que doit-on vérifier quand un *pseudowire* reste à l'état `DOWN` ?
   <details><summary>Réponse</summary>

   Le LSP de transport (`ping mpls`), la session LDP ciblée, l'identifiant, la MTU, le type et le *control word* des deux côtés, l'état du port du client.

   </details>
4. Différence entre VPWS, VPLS et EVPN ?
   <details><summary>Réponse</summary>

   VPWS : point à point. VPLS : multipoint par maillage de *pseudowires* et apprentissage dans le plan de données. EVPN : multipoint (ou point à point) avec apprentissage dans le plan de contrôle BGP.

   </details>
5. Qu'apporte EVPN par rapport à VPLS ?
   <details><summary>Réponse</summary>

   Moins de diffusion, *multihoming* actif-actif, convergence rapide, un seul plan de contrôle (BGP) pour les services de niveau 2 et 3.

   </details>
6. À quoi sert le *control word* ?
   <details><summary>Réponse</summary>

   Un mot de 4 octets après les étiquettes, qui évite qu'un équipement du cœur prenne la trame pour un paquet IP (et la répartisse mal en ECMP), et qui permet le séquencement.

   </details>

[Solution complète](../tome-3-ccie/3.18-l2vpn-vpws-evpn/SOLUTION.md)

### 3.19 · [Segment Routing et TI-LFA sur le cœur de TransitNet](../tome-3-ccie/3.19-segment-routing-ti-lfa/)

1. Différence entre *prefix-SID* et *adjacency-SID* ?
   <details><summary>Réponse</summary>

   *Prefix-SID* : identifiant global d'un préfixe (souvent la loopback d'un nœud), pris dans le SRGB ; *adjacency-SID* : identifiant local d'un lien, qui force le passage par ce lien.

   </details>
2. Qu'est-ce que le SRGB, et pourquoi le garder identique partout ?
   <details><summary>Réponse</summary>

   Le bloc d'étiquettes réservé aux SID globaux. Identique partout, une destination a la même étiquette sur tous les routeurs.

   </details>
3. Comment migrer de LDP à SR sans coupure ?
   <details><summary>Réponse</summary>

   Activer SR partout en gardant LDP préféré, puis préférer SR routeur par routeur, vérifier, et retirer LDP. Avec des îlots LDP, un *mapping server* donne des SID aux préfixes des routeurs sans SR.

   </details>
4. Qu'est-ce qu'un LFA, et pourquoi ne protège-t-il pas toutes les topologies ?
   <details><summary>Réponse</summary>

   Un voisin qui joint la destination sans repasser par la source. Dans les anneaux et beaucoup de topologies réelles, aucun voisin ne remplit la condition.

   </details>
5. Que fait TI-LFA de plus ? Pourquoi « post-convergence » ?
   <details><summary>Réponse</summary>

   Il calcule le chemin après convergence et y pousse le trafic par une liste de segments, quel que soit le voisin : protection de 100 % des liens si la topologie le permet, et pas de changement de chemin après la convergence.

   </details>
6. Que sont les espaces P et Q ?
   <details><summary>Réponse</summary>

   P : les nœuds que la source joint sans passer par l'élément protégé. Q : les nœuds qui joignent la destination sans passer par lui. Un nœud PQ, ou un couple P et Q reliés, donne le point de bascule du secours.

   </details>

[Solution complète](../tome-3-ccie/3.19-segment-routing-ti-lfa/SOLUTION.md)

### 3.20 · [BGP opérateur : réflecteurs hiérarchiques, communautés et RPKI](../tome-3-ccie/3.20-bgp-operateur/)

1. Que contiennent `originator-id` et `cluster-list`, et à quoi servent-ils ?
   <details><summary>Réponse</summary>

   `originator-id` : le routeur qui a injecté la route dans l'AS ; `cluster-list` : les clusters traversés. Ils empêchent les boucles de réflexion.

   </details>
2. Qu'est-ce qu'un réflecteur hiérarchique, et quand en a-t-on besoin ?
   <details><summary>Réponse</summary>

   Un réflecteur client d'un autre réflecteur : pour les très grands réseaux (régions, points de présence), où un seul niveau ferait trop de sessions.

   </details>
3. Qu'est-ce que la règle *valley-free* ?
   <details><summary>Réponse</summary>

   Une route apprise d'un pair ou d'un fournisseur ne s'annonce qu'aux clients ; une route de client s'annonce à tout le monde.

   </details>
4. Pourquoi les communautés plutôt que des listes de préfixes dans les politiques d'un opérateur ?
   <details><summary>Réponse</summary>

   Les communautés suivent la route d'un bout à l'autre de l'AS : la politique se décide une fois, à l'entrée, et s'applique partout à la sortie, sans maintenir de listes de préfixes.

   </details>
5. Que vérifie RPKI, et quels sont les trois états d'une route ?
   <details><summary>Réponse</summary>

   Que l'AS d'origine est autorisé à annoncer le préfixe à cette longueur : valide, invalide, non trouvé.

   </details>
6. Pourquoi ne rejette-t-on que les routes invalides ?
   <details><summary>Réponse</summary>

   Parce que l'absence de ROA est encore fréquente : rejeter le « non trouvé » couperait des réseaux légitimes.

   </details>

[Solution complète](../tome-3-ccie/3.20-bgp-operateur/SOLUTION.md)

### 3.21 · [NetBox, source de vérité du réseau](../tome-3-ccie/3.21-netbox-source-de-verite/)

1. Pourquoi une source de vérité, alors que la configuration des équipements existe déjà ?
   <details><summary>Réponse</summary>

   La configuration dit ce que le réseau **est**, pas ce qu'il **doit** être : une erreur s'y installe comme une vérité. Une source de vérité unique évite les copies divergentes dans chaque outil, et permet de contrôler le réseau.

   </details>
2. Que contient le DCIM, que contient l'IPAM ?
   <details><summary>Réponse</summary>

   DCIM : l'infrastructure physique et logique (sites, baies, équipements, interfaces, câbles, alimentation). IPAM : l'adressage (agrégats, préfixes, plages, adresses, VLAN, VRF).

   </details>
3. Qu'est-ce qu'un gabarit d'interface, un contexte de configuration ?
   <details><summary>Réponse</summary>

   Un gabarit d'interface décrit les ports d'un type d'équipement, instanciés à la création de chaque équipement. Un contexte de configuration est un ensemble de données JSON rattaché à des équipements selon des critères (site, rôle, plateforme…), fusionné par poids.

   </details>
4. Comment rendre un script de chargement idempotent ?
   <details><summary>Réponse</summary>

   Chercher par une clé stable avant de créer, comparer avant de modifier, et ne jamais supposer l'état de départ.

   </details>
5. Que faire d'un écart entre NetBox et le réseau ?
   <details><summary>Réponse</summary>

   Décider qui a raison, corriger du bon côté, et corriger le processus qui l'a produit.

   </details>
6. Comment sécuriser l'accès à l'API de NetBox ?
   <details><summary>Réponse</summary>

   Jetons par outil avec des droits minimaux (lecture seule pour l'inventaire), HTTPS, expiration des jetons, journalisation des modifications (*changelog*).

   </details>

[Solution complète](../tome-3-ccie/3.21-netbox-source-de-verite/SOLUTION.md)

### 3.22 · [Ansible piloté par NetBox](../tome-3-ccie/3.22-ansible-netbox/)

1. Inventaire statique ou dynamique : avantages et risques ?
   <details><summary>Réponse</summary>

   Statique : simple, mais une copie de plus à tenir à jour. Dynamique : toujours à jour, mais dépend de la disponibilité de NetBox et de la qualité de ses données.

   </details>
2. Qu'est-ce qu'un contexte de configuration aplati ?
   <details><summary>Réponse</summary>

   Les données JSON des contextes qui s'appliquent à l'équipement, fusionnées puis transformées en variables d'hôte de premier niveau.

   </details>
3. Différence entre les états `merged`, `replaced`, `overridden` et `deleted` des modules de ressources ?
   <details><summary>Réponse</summary>

   `merged` : ajoute ou modifie ; `replaced` : remplace la configuration des objets cités ; `overridden` : remplace celle de tous les objets du type ; `deleted` : supprime.

   </details>
4. Dans quel ordre traite-t-on un changement quand NetBox est la source de vérité ?
   <details><summary>Réponse</summary>

   Demande, enregistrement dans NetBox, prévisualisation, déploiement, contrôle (écarts et tests).

   </details>
5. Quelles données vont du réseau vers NetBox ?
   <details><summary>Réponse</summary>

   Les faits constatés : numéros de série, versions, état de fonctionnement, voisins découverts.

   </details>
6. Pourquoi générer des configurations complètes, et que faut-il pour que ce soit possible ?
   <details><summary>Réponse</summary>

   Pour pouvoir analyser, comparer et tester une configuration avant de la déployer ; il faut que la source de vérité contienne toutes les données qui la composent.

   </details>

[Solution complète](../tome-3-ccie/3.22-ansible-netbox/SOLUTION.md)

### 3.23 · [Intégration continue réseau : Git, Batfish et pyATS](../tome-3-ccie/3.23-ci-reseau/)

1. Qu'apporte Git à l'automatisation réseau, au-delà de la sauvegarde ?
   <details><summary>Réponse</summary>

   L'historique de chaque changement (qui, quoi, pourquoi), la relecture par un pair, le retour à une version précédente, et le point de départ des tests automatiques.

   </details>
2. Que fait Batfish, et qu'est-ce qu'il ne peut pas voir ?
   <details><summary>Réponse</summary>

   Il modélise le réseau à partir des configurations pour vérifier le routage, le filtrage et la cohérence avant déploiement ; il ne voit pas l'état réel (pannes, voisins inattendus, bogues logiciels, ce qui n'est pas configuré).

   </details>
3. Que fait pyATS (et Genie), et à quel moment l'utiliser ?
   <details><summary>Réponse</summary>

   pyATS se connecte aux équipements, Genie en structure l'état (analyseurs, modèles) : vérifications et comparaisons après un changement, ou surveillance de l'état.

   </details>
4. Qu'est-ce qu'une chaîne d'intégration continue pour un réseau, étape par étape ?
   <details><summary>Réponse</summary>

   Demande de fusion, contrôles (style, syntaxe), génération, analyse, revue, fusion, déploiement, vérification, et retour arrière si besoin.

   </details>
5. Où ranger les secrets d'une chaîne d'intégration ?
   <details><summary>Réponse</summary>

   Dans le gestionnaire de secrets de la plateforme (secrets du dépôt) ou un coffre dédié ; jamais dans le dépôt, même chiffrés sans contrôle d'accès.

   </details>
6. Comment éviter qu'un changement validé par les tests casse tout de même la production ?
   <details><summary>Réponse</summary>

   Un environnement de test fidèle, un déploiement progressif (un site d'abord), une vérification automatique et un retour arrière automatique.

   </details>

[Solution complète](../tome-3-ccie/3.23-ci-reseau/SOLUTION.md)

### 3.24 · [Télémétrie : gNMI, MDT, Telegraf, InfluxDB et Grafana](../tome-3-ccie/3.24-telemetrie-gnmi/)

1. Différence entre télémétrie *dial-in* et *dial-out* ?
   <details><summary>Réponse</summary>

   En *dial-in*, le collecteur ouvre la session et s'abonne ; en *dial-out*, le routeur, configuré pour cela, se connecte au collecteur et pousse.

   </details>
2. Différence entre les modes `sample` et `on_change` ?
   <details><summary>Réponse</summary>

   `sample` envoie à intervalle fixe ; `on_change` seulement quand la valeur change (après une synchronisation initiale).

   </details>
3. Qu'est-ce qu'un chemin gNMI, et que change l'origine (`openconfig`, natif) ?
   <details><summary>Réponse</summary>

   Un chemin dans un modèle YANG (avec clés de liste) ; l'origine précise quel arbre de modèles (OpenConfig, natif) est visé.

   </details>
4. Pourquoi la télémétrie charge-t-elle moins le routeur que SNMP à cadence égale ?
   <details><summary>Réponse</summary>

   Le routeur prépare les données en interne et les pousse d'un seul flux, sans requêtes ni parcours de MIB répétés.

   </details>
5. Comment calculer un débit à partir de compteurs ?
   <details><summary>Réponse</summary>

   Dérivée du compteur d'octets dans le temps, en ignorant les remises à zéro, multipliée par 8.

   </details>
6. Quels encodages connais-tu, et lequel choisir ?
   <details><summary>Réponse</summary>

   JSON ou JSON_IETF (lisible), protobuf (`gpb`, `kvgpb` : compact) ; protobuf pour les gros volumes.

   </details>

[Solution complète](../tome-3-ccie/3.24-telemetrie-gnmi/SOLUTION.md)

### 3.25 · [Programmabilité à l'échelle : transactions NETCONF et RESTCONF en parallèle](../tome-3-ccie/3.25-netconf-restconf-echelle/)

1. À quoi sert la base candidate ?
   <details><summary>Réponse</summary>

   À préparer et valider une modification sans toucher à la configuration active, puis à la publier d'un coup.

   </details>
2. Qu'est-ce qu'un *commit* confirmé, et à quoi sert `persist` ?
   <details><summary>Réponse</summary>

   Une publication provisoire, annulée automatiquement si elle n'est pas confirmée à temps ; `persist` permet de confirmer ou d'annuler depuis une autre session.

   </details>
3. Comment obtenir un changement en tout ou rien sur plusieurs équipements ?
   <details><summary>Réponse</summary>

   Verrouiller, préparer et valider partout, publier partout en *commit* confirmé, vérifier, puis confirmer partout ; au moindre échec, abandonner ou annuler partout.

   </details>
4. NETCONF ou RESTCONF : lequel pour des transactions, lequel pour des lectures simples ?
   <details><summary>Réponse</summary>

   NETCONF pour les transactions (bases, verrous, validation, *commit* confirmé) ; RESTCONF pour des lectures et des modifications simples, ciblées, depuis n'importe quel langage HTTP.

   </details>
5. Pourquoi paralléliser, et jusqu'où ?
   <details><summary>Réponse</summary>

   Parce que le temps est surtout de l'attente réseau ; jusqu'à la limite du collecteur, des serveurs d'authentification et des équipements.

   </details>
6. Qu'est-ce qu'une écriture idempotente en RESTCONF ?
   <details><summary>Réponse</summary>

   Une écriture qui produit le même résultat si on la répète : comparer avant d'écrire, et écrire seulement la ressource visée (`PATCH` ciblé).

   </details>

[Solution complète](../tome-3-ccie/3.25-netconf-restconf-echelle/SOLUTION.md)

### 3.26 · [Supervision : LibreNMS, SNMPv3, Syslog et alertes](../tome-3-ccie/3.26-supervision-librenms/)

1. Qu'apporte SNMPv3 par rapport à SNMPv2c ?
   <details><summary>Réponse</summary>

   L'authentification des messages et le chiffrement (`authPriv`), des utilisateurs et des vues au lieu d'une communauté en clair.

   </details>
2. Sondage, interruptions, Syslog : à quoi sert chacun ?
   <details><summary>Réponse</summary>

   Le sondage mesure régulièrement (tendances, graphiques) ; les interruptions et Syslog signalent les événements sur le moment.

   </details>
3. Pourquoi superviser par la loopback ?
   <details><summary>Réponse</summary>

   Elle ne dépend d'aucune interface physique : elle reste joignable tant qu'un chemin existe.

   </details>
4. Qu'est-ce qu'une bonne alerte ? Une mauvaise ?
   <details><summary>Réponse</summary>

   Bonne : rare, liée à une action, avec le contexte pour agir. Mauvaise : fréquente, sans action possible, qu'on finit par ignorer.

   </details>
5. Pourquoi des fenêtres de maintenance ?
   <details><summary>Réponse</summary>

   Pour ne pas alerter sur les interventions prévues, et garder la confiance dans les alertes.

   </details>
6. Supervision par sondage ou télémétrie : comment choisir ?
   <details><summary>Réponse</summary>

   Sondage pour l'inventaire, la disponibilité et les tendances sur tout le parc ; télémétrie pour la précision et les volumes là où c'est nécessaire.

   </details>

[Solution complète](../tome-3-ccie/3.26-supervision-librenms/SOLUTION.md)

### 3.27 · [Campus fabric LISP/VXLAN sur Catalyst 9000v (SD-Access à la main)](../tome-3-ccie/3.27-campus-fabric-lisp-vxlan/)

1. Quels sont les rôles d'une fabric SD-Access, et que fait chacun ?
   <details><summary>Réponse</summary>

   *Edge* (raccorde les hôtes, découvre et enregistre les EID, passerelle *anycast*), *control plane* (MS/MR, base des EID), *border* (sortie vers le reste du réseau, PxTR), plus le contrôleur Wi-Fi et Catalyst Center.

   </details>
2. Pourquoi LISP dans le plan de contrôle et VXLAN dans le plan de données ?
   <details><summary>Réponse</summary>

   LISP sépare l'identité (EID) et la localisation (RLOC) et ne publie que ce qui est demandé ; VXLAN transporte la trame complète et l'identifiant de réseau virtuel (et le groupe).

   </details>
3. Qu'est-ce qu'un EID, un RLOC, un *map-cache* ?
   <details><summary>Réponse</summary>

   EID : adresse d'un hôte ; RLOC : adresse du nœud de fabric derrière lequel il se trouve ; *map-cache* : correspondances EID-RLOC apprises à la demande.

   </details>
4. Comment fonctionne la mobilité d'un hôte dans la fabric ?
   <details><summary>Réponse</summary>

   Le nouvel *edge* enregistre l'EID, le *map-server* notifie l'ancien, les caches périmés sont corrigés par SMR.

   </details>
5. À quoi sert la bordure, et qu'est-ce qu'un PxTR ?
   <details><summary>Réponse</summary>

   Elle relie la fabric au reste du réseau, en traduisant entre LISP/VXLAN et le routage classique ; un PxTR est un *proxy* d'entrée et de sortie pour les destinations hors fabric.

   </details>
6. Pourquoi une passerelle *anycast* ?
   <details><summary>Réponse</summary>

   Pour que chaque *edge* soit la passerelle locale de tous les réseaux, et qu'un hôte qui bouge garde la même passerelle.

   </details>

[Solution complète](../tome-3-ccie/3.27-campus-fabric-lisp-vxlan/SOLUTION.md)

## Tome 4 · Objectif CCIE

### 4.01 · [OSPF en profondeur : NSSA, adresse de transfert, aires isolées et filtrage](../tome-4-objectif-ccie/4.01-ospf-profondeur/)

1. Décris les types de LSA 1 à 7 et l'endroit où chacun circule.
   <details><summary>Réponse</summary>

   Type 1 (routeur) et type 2 (réseau, produit par le DR) : dans leur aire. Type 3 (résumé) : produit par les ABR entre aires. Type 4 (ASBR) : produit par les ABR pour joindre un ASBR d'une autre aire. Type 5 (externe) : dans tout le domaine sauf les aires stub et NSSA. Type 7 : externe dans une NSSA, traduite en type 5 par un ABR.

   </details>
2. Qu'est-ce que l'adresse de transfert d'une LSA externe, et quand est-elle renseignée ?
   <details><summary>Réponse</summary>

   C'est l'adresse vers laquelle router le trafic à destination de l'externe, à la place de l'ASBR. Elle est renseignée quand le prochain saut de l'ASBR est sur une interface OSPF de type diffusion (type 5), et presque toujours en type 7. Elle doit être joignable par une route OSPF interne.

   </details>
3. Comment est élu le traducteur d'une NSSA ? Comment le forcer ?
   <details><summary>Réponse</summary>

   Parmi les ABR de la NSSA, celui de Router-ID le plus élevé. `area X nssa translate type7 always` force le rôle (bit Nt).

   </details>
4. Pourquoi un lien virtuel ne peut-il pas traverser une aire stub ou NSSA ?
   <details><summary>Réponse</summary>

   Le lien virtuel suppose que l'aire de transit porte toute la base, types 4 et 5 compris ; une aire stub ou NSSA ne les porte pas.

   </details>
5. Quels sont les symptômes d'une incohérence de type de réseau ? D'une incohérence de MTU ?
   <details><summary>Réponse</summary>

   Type de réseau : voisins `FULL` mais routes absentes (LSA incohérentes), ou adjacence qui oscille si les temporisations diffèrent. MTU : voisins bloqués en `EXSTART`/`EXCHANGE`.

   </details>
6. Quelle différence entre `prefix-suppression`, `passive-interface` et un filtrage de type 3 ?
   <details><summary>Réponse</summary>

   `prefix-suppression` garde l'adjacence et le calcul SPF, mais n'annonce plus le préfixe de transit ; `passive-interface` annonce le préfixe sans former d'adjacence ; un filtrage de type 3 agit sur un ABR, entre aires, et ne retire rien à l'intérieur de l'aire.

   </details>

[Solution complète](../tome-4-objectif-ccie/4.01-ospf-profondeur/SOLUTION.md)

### 4.02 · [EIGRP en profondeur : mode nommé, stub et leak-map, variance, résumés et filtrage par étiquette](../tome-4-objectif-ccie/4.02-eigrp-profondeur/)

1. Qu'est-ce que la condition de faisabilité, et pourquoi garantit-elle l'absence de boucle ?
   <details><summary>Réponse</summary>

   Un voisin est successeur réalisable si sa distance annoncée est strictement inférieure à la meilleure distance actuelle : il est alors forcément plus proche de la destination que nous, donc son chemin ne repasse pas par nous.

   </details>
2. Que change le mode stub sur les requêtes ? Et `leak-map` ?
   <details><summary>Réponse</summary>

   Un stub n'est plus interrogé par ses voisins et n'annonce que certains types de routes. `leak-map` lui permet de réannoncer des routes apprises choisies, donc de servir de transit sur mesure.

   </details>
3. Pourquoi deux routeurs avec le même Router-ID posent-ils problème en EIGRP, et seulement pour certaines routes ?
   <details><summary>Réponse</summary>

   Une route externe porte l'identifiant du routeur qui l'a redistribuée ; un routeur rejette une externe portant son propre identifiant. Les routes internes ne sont pas touchées.

   </details>
4. Qu'apportent les métriques larges, et pourquoi un `rib-scale` ?
   <details><summary>Réponse</summary>

   Elles évitent la saturation de la métrique 32 bits sur les liens au-delà de 1 Gb/s et distinguent les liens rapides. La table de routage restant en 32 bits, la métrique y est divisée par `rib-scale`.

   </details>
5. Comment migrer du mode classique au mode nommé sans coupure ?
   <details><summary>Réponse</summary>

   `eigrp upgrade-cli <nom>` sous le processus classique, routeur par routeur : la conversion se fait sur place, sans réinitialiser les adjacences.

   </details>
6. Qu'est-ce qu'une route SIA, et comment la prévenir ?
   <details><summary>Réponse</summary>

   Une route restée active trop longtemps faute de réponse. Préventions : stubs, résumés, filtrage pour borner les requêtes, liens stables ; le mécanisme SIA-Query limite les dégâts.

   </details>

[Solution complète](../tome-4-objectif-ccie/4.02-eigrp-profondeur/SOLUTION.md)

### 4.03 · [BGP en profondeur : confédération, local-as, communautés et politiques des opérateurs](../tome-4-objectif-ccie/4.03-bgp-profondeur/)

1. Pourquoi faut-il `ebgp-multihop` entre deux pairs de confédération qui utilisent leurs loopbacks ?
   <details><summary>Réponse</summary>

   Les pairs de confédération entre sous-AS suivent les règles eBGP : TTL de 1 et contrôle de connexion directe. Entre loopbacks, le paquet fait deux sauts.

   </details>
2. Qu'est-ce que le GTSM, et pourquoi faut-il le configurer des deux côtés ?
   <details><summary>Réponse</summary>

   Le GTSM fixe le TTL sortant à 255 et refuse les paquets dont le TTL est trop bas : seul un voisin réellement adjacent peut parler. Chacun vérifie les paquets de l'autre, donc les deux côtés doivent émettre à 255.

   </details>
3. À quoi servent `local-as`, `no-prepend`, `replace-as` et `dual-as` lors d'une fusion ?
   <details><summary>Réponse</summary>

   Ils permettent de garder l'ancien AS face aux voisins existants pendant une fusion : se présenter sous l'ancien AS (`local-as`), ne pas l'ajouter aux chemins reçus (`no-prepend`), le substituer au nouveau dans les chemins envoyés (`replace-as`), et accepter les deux numéros (`dual-as`).

   </details>
4. Quelle différence entre les communautés `no-export`, `no-advertise` et `local-AS` dans une confédération ?
   <details><summary>Réponse</summary>

   `no-export` : pas en dehors de la confédération. `no-advertise` : à aucun voisin. `local-AS` : pas en dehors du sous-AS.

   </details>
5. Pourquoi un `as-path prepend` est-il parfois sans effet chez l'opérateur ?
   <details><summary>Réponse</summary>

   L'opérateur fixe souvent la préférence locale selon le type de voisin (client, pair, transit) ; cette étape passe avant la longueur d'AS-path. Il faut utiliser ses communautés.

   </details>
6. Confédération ou réflecteurs de routes : comment choisir ?
   <details><summary>Réponse</summary>

   Réflecteurs dans la plupart des cas (simples, progressifs) ; confédération quand on veut des domaines IGP et administratifs séparés, ou lors d'une fusion.

   </details>

[Solution complète](../tome-4-objectif-ccie/4.03-bgp-profondeur/SOLUTION.md)

### 4.04 · [Redistribution multipoint : étiquettes, distances administratives et domaines imbriqués](../tome-4-objectif-ccie/4.04-redistribution-multipoint/)

1. Pourquoi la redistribution mutuelle en plusieurs points crée-t-elle des boucles ?
   <details><summary>Réponse</summary>

   Une route redistribuée d'un domaine A vers B peut revenir dans A par l'autre point, avec une distance ou une métrique qui la fait préférer à l'originale : elle pointe alors vers l'autre point, qui pointe vers le premier.

   </details>
2. Quelles sont les distances administratives d'EIGRP interne, EIGRP externe, OSPF et eBGP, et en quoi posent-elles problème ici ?
   <details><summary>Réponse</summary>

   EIGRP interne 90, eBGP 20, OSPF 110, EIGRP externe 170, iBGP 200. Une externe EIGRP (170) perd contre sa propre copie OSPF (110).

   </details>
3. Comment les étiquettes empêchent-elles la réinjection ?
   <details><summary>Réponse</summary>

   Une route reçoit à sa redistribution une étiquette qui la suit dans l'autre domaine ; au point de redistribution suivant, une route-map refuse les routes portant cette étiquette.

   </details>
4. Pourquoi faut-il une métrique d'amorçage pour redistribuer dans EIGRP ?
   <details><summary>Réponse</summary>

   EIGRP calcule une métrique composite qui n'a pas d'équivalent dans le protocole d'origine : sans métrique fournie, elle est infinie.

   </details>
5. Qu'est-ce qu'une route de rejet, et quand devient-elle dangereuse ?
   <details><summary>Réponse</summary>

   Une route vers `Null0` créée par un résumé pour éviter les boucles ; elle devient dangereuse quand sa distance la place sous la vraie route (elle jette du trafic valide) ou au-dessus d'un résumé identique venu d'ailleurs (boucle entre ASBR).

   </details>
6. Comment rendre un comportement de redistribution déterministe ?
   <details><summary>Réponse</summary>

   Étiquettes, distances ciblées, filtrage explicite, et tests d'ordre de démarrage.

   </details>

[Solution complète](../tome-4-objectif-ccie/4.04-redistribution-multipoint/SOLUTION.md)

### 4.05 · [Multicast avancé : BSR, Auto-RP, SSM, MSDP et MBGP entre deux domaines](../tome-4-objectif-ccie/4.05-multicast-avance/)

1. Comparer BSR et Auto-RP : transport des messages, sécurité, interopérabilité.
   <details><summary>Réponse</summary>

   BSR est standard (PIMv2), ses messages vont de proche en proche ; Auto-RP est propriétaire, transporté en multicast dense sur deux groupes, et utilise un agent de mappage. BSR ne filtre pas les annonces nativement ; Auto-RP permet de filtrer les candidats (`ip pim rp-announce-filter`).

   </details>
2. Pourquoi faut-il `ip pim autorp listener` dans un réseau en mode *sparse* ?
   <details><summary>Réponse</summary>

   Les groupes Auto-RP sont propagés en mode dense ; un réseau *sparse* ne les relaie pas sans `autorp listener` (ou `sparse-dense-mode`).

   </details>
3. Qu'est-ce que le contrôle RPF, et comment MBGP permet-il de séparer topologies unicast et multicast ?
   <details><summary>Réponse</summary>

   Un paquet multicast n'est accepté que s'il arrive sur l'interface qu'emprunterait l'unicast vers la source. MBGP fournit une table de routes réservée au contrôle RPF, ce qui permet d'avoir un chemin multicast différent du chemin unicast.

   </details>
4. À quoi sert MSDP, et que contient une SA ?
   <details><summary>Réponse</summary>

   MSDP permet à un RP d'apprendre les sources actives des autres domaines. Une SA contient l'adresse de la source, le groupe et l'adresse du RP d'origine.

   </details>
5. Pourquoi SSM n'a-t-il besoin ni de RP ni de MSDP ?
   <details><summary>Réponse</summary>

   Le récepteur indique lui-même la source (IGMPv3) : l'arbre est construit directement vers elle.

   </details>
6. Comment délimiter un domaine multicast ?
   <details><summary>Réponse</summary>

   `ip multicast boundary` (trafic et état), `ip pim bsr-border` (BSR), filtrage Auto-RP, `ip msdp sa-filter` et des plages administratives (`239.0.0.0/8`) cohérentes.

   </details>

[Solution complète](../tome-4-objectif-ccie/4.05-multicast-avance/SOLUTION.md)

### 4.06 · [IPv6 de bout en bout : délégation de préfixe, SLAAC et DHCPv6, sécurité du premier saut, OSPFv3 et tunnel 6in4](../tome-4-objectif-ccie/4.06-ipv6-bout-en-bout/)

1. Que signifient les drapeaux M, O et A, et quelles combinaisons rencontre-t-on ?
   <details><summary>Réponse</summary>

   M (*managed*) : les adresses viennent de DHCPv6 ; O (*other*) : les autres paramètres viennent de DHCPv6 ; A (*autonomous*, par préfixe) : SLAAC autorisé sur ce préfixe. Combinaisons courantes : A seul (SLAAC sans DNS, ou DNS par l'option RDNSS), A + O (SLAAC et DHCPv6 sans état), M sans A (DHCPv6 avec état).

   </details>
2. Pourquoi DHCPv6 ne fournit-il pas de passerelle par défaut ?
   <details><summary>Réponse</summary>

   Le choix du routeur est confié au Neighbor Discovery (annonces de routeur, préférences, durée de vie), qui sait détecter la disparition d'un routeur.

   </details>
3. Qu'est-ce qu'un préfixe général, et à quoi sert-il avec la délégation de préfixe ?
   <details><summary>Réponse</summary>

   Un préfixe nommé, appris par délégation ou configuré, à partir duquel on construit des adresses ; quand le préfixe change, les adresses suivent.

   </details>
4. Quels messages ICMPv6 faut-il toujours laisser passer, et pourquoi ?
   <details><summary>Réponse</summary>

   NS et NA (résolution d'adresse), RS et RA (routeurs), *Packet Too Big* (découverte de la MTU), *Time Exceeded* et *Destination Unreachable* (diagnostic), et les messages DHCPv6 si l'on en dépend.

   </details>
5. Comment fonctionne RA Guard, et quelles sont ses limites ?
   <details><summary>Réponse</summary>

   Le commutateur classe chaque port (hôte ou routeur) et rejette les annonces de routeur reçues sur les ports hôtes. Limites : en-têtes d'extension et fragmentation, attaques entre deux hôtes d'un même port, besoin d'une politique par port.

   </details>
6. Pourquoi OSPFv3 a-t-il besoin d'un Router-ID IPv4 ?
   <details><summary>Réponse</summary>

   Le format des LSA et l'élection DR/BDR reposent sur un identifiant de 32 bits, hérité d'OSPFv2.

   </details>

[Solution complète](../tome-4-objectif-ccie/4.06-ipv6-bout-en-bout/SOLUTION.md)

### 4.07 · [QoS de bout en bout : frontière de confiance, marquage, QoS hiérarchique sur tunnel et mesure par IP SLA](../tome-4-objectif-ccie/4.07-qos-bout-en-bout/)

1. Qu'est-ce qu'une frontière de confiance, et où la placer ?
   <details><summary>Réponse</summary>

   La limite à partir de laquelle on croit le marquage reçu. On la place au plus près de la source, sur l'équipement d'accès, en ne croyant que les équipements administrés (téléphones, serveurs), et en limitant ce qu'on leur accorde.

   </details>
2. Différence entre lissage et police ? Quand utiliser l'un ou l'autre ?
   <details><summary>Réponse</summary>

   Le lissage retarde (file et temporisation) pour respecter un débit ; la police jette ou remarque immédiatement au-delà. On lisse vers un débit contractuel en sortie, on police à l'entrée ou pour plafonner une classe.

   </details>
3. Pourquoi une LLQ sur une interface rapide ne protège-t-elle pas la voix quand le goulot est chez l'opérateur ?
   <details><summary>Réponse</summary>

   La file ne se remplit jamais sur une interface plus rapide que le goulot : la priorité n'a rien à ordonner, et les pertes ont lieu plus loin.

   </details>
4. Qu'est-ce que la QoS hiérarchique, et pourquoi le parent lisse-t-il ?
   <details><summary>Réponse</summary>

   Une politique dans une politique : le parent fixe un débit (lissage), l'enfant partage ce débit entre les classes. Le parent crée la congestion là où l'enfant peut agir.

   </details>
5. Que fait `qos pre-classify`, et quand est-il nécessaire ?
   <details><summary>Réponse</summary>

   Elle conserve l'en-tête d'origine pour la classification sur l'interface physique de sortie d'un tunnel (GRE, IPsec). Nécessaire quand la politique est sur l'interface physique et classe sur autre chose que le DSCP.

   </details>
6. Quelles métriques d'IP SLA décrivent la qualité de la voix ?
   <details><summary>Réponse</summary>

   Délai aller-retour, gigue dans chaque sens, pertes dans chaque sens, et le MOS (ou ICPIF) calculé à partir d'eux.

   </details>

[Solution complète](../tome-4-objectif-ccie/4.07-qos-bout-en-bout/SOLUTION.md)

### 4.08 · [DMVPN double hub et front-door VRF : IKEv2, BGP dynamique et raccourcis de phase 3](../tome-4-objectif-ccie/4.08-dmvpn-double-hub-fvrf/)

1. Qu'est-ce qu'une front-door VRF, et que règle-t-elle ?
   <details><summary>Réponse</summary>

   Une VRF qui ne contient que l'accès Internet (interface et route par défaut) ; le tunnel l'utilise pour l'encapsulation, la table globale reste celle de l'entreprise. Elle règle le conflit des routes par défaut et le routage récursif.

   </details>
2. Différences entre les phases 1, 2 et 3 de DMVPN ?
   <details><summary>Réponse</summary>

   Phase 1 : hub-and-spoke (GRE point à point côté agences). Phase 2 : mGRE partout, les agences gardent les routes précises avec le prochain saut de l'agence distante (pas d'agrégat sur le hub). Phase 3 : redirection et raccourci, les hubs peuvent agréger, les agences installent des routes NHRP.

   </details>
3. Comment fonctionnent la redirection et le raccourci NHRP ?
   <details><summary>Réponse</summary>

   Le hub détecte un paquet qui ressort par le tunnel d'entrée et envoie une redirection à la source ; la source demande une résolution, la destination répond directement ; la source installe une route NHRP (`H`) ou modifie le prochain saut (`%`, NHO).

   </details>
4. Pourquoi un `match fvrf` dans le profil IKEv2 ?
   <details><summary>Réponse</summary>

   Le profil est choisi selon l'identité et la VRF d'arrivée des paquets IKE ; sans `match fvrf`, seule la table globale est concernée.

   </details>
5. Quel intérêt aux voisins BGP dynamiques sur un hub ?
   <details><summary>Réponse</summary>

   Le hub n'a pas à connaître ses agences : toute adresse de la plage peut ouvrir une session, ce qui simplifie l'ajout d'agences.

   </details>
6. Pourquoi les hubs n'envoient-ils qu'un agrégat en phase 3 ?
   <details><summary>Réponse</summary>

   Pour réduire la table et les mises à jour des agences ; la phase 3 retrouve la route précise par NHRP quand elle est utile.

   </details>

[Solution complète](../tome-4-objectif-ccie/4.08-dmvpn-double-hub-fvrf/SOLUTION.md)

### 4.09 · [Commutation en profondeur : région MST, frontière avec Rapid PVST+, EtherChannel et protections](../tome-4-objectif-ccie/4.09-commutation-mst-pvst/)

1. Qu'est-ce qui définit une région MST ?
   <details><summary>Réponse</summary>

   Le nom, le numéro de révision et la table d'affectation des VLAN aux instances (résumés dans le *digest* des BPDU).

   </details>
2. Qu'est-ce que l'IST, la CIST, et un port de frontière ?
   <details><summary>Réponse</summary>

   L'IST est l'instance 0 à l'intérieur d'une région ; la CIST est l'arbre unique qui relie les régions et les ponts STP/RSTP/PVST+ ; un port de frontière relie la région à un pont d'une autre région ou d'un autre protocole.

   </details>
3. Comment MST interagit-il avec PVST+, et pourquoi la racine doit-elle se trouver dans la région ?
   <details><summary>Réponse</summary>

   Le port de frontière simule PVST+ en envoyant la CIST dans chaque VLAN. Si la racine est dans la région, tous les BPDU PVST+ reçus doivent lui être inférieurs ; si elle est côté PVST+, le VLAN 1 doit porter la racine et les autres VLAN des racines égales ou supérieures. En pratique, on garde la racine dans la région.

   </details>
4. Quelle différence entre Root Guard, Loop Guard et BPDU Guard ?
   <details><summary>Réponse</summary>

   Root Guard : empêche un port de devenir port racine (BPDU supérieurs). Loop Guard : empêche un port racine ou bloqué de devenir désigné faute de BPDU. BPDU Guard : désactive un port d'accès qui reçoit un BPDU.

   </details>
5. Que fait la garde contre les mauvaises configurations d'EtherChannel ?
   <details><summary>Réponse</summary>

   Elle détecte qu'un côté forme un canal et pas l'autre (BPDU reçus sur plusieurs ports) et désactive le canal pour éviter une boucle.

   </details>
6. Pourquoi ne peut-on pas répartir les VLAN à la frontière d'une région ?
   <details><summary>Réponse</summary>

   Les états des ports de frontière sont calculés par la CIST seule, identiques pour tous les VLAN.

   </details>

[Solution complète](../tome-4-objectif-ccie/4.09-commutation-mst-pvst/SOLUTION.md)

### 4.10 · [Sécurité de l'infrastructure en profondeur : couche 2, plan de gestion, CoPP, iACL et uRPF](../tome-4-objectif-ccie/4.10-securite-infrastructure/)

1. Que fait le DHCP snooping, et que construit-il pour DAI et IP Source Guard ?
   <details><summary>Réponse</summary>

   Il sépare les ports fiables (serveurs, liens montants) des autres, jette les messages de serveur venus des ports non fiables et construit une table des liaisons (MAC, IP, VLAN, port), utilisée par DAI et IP Source Guard.

   </details>
2. Pourquoi l'option 82 pose-t-elle problème avec un serveur DHCP IOS ?
   <details><summary>Réponse</summary>

   Le commutateur ajoute l'option 82 sans renseigner `giaddr` ; le serveur IOS rejette ce cas, sauf si l'interface est déclarée de confiance (`ip dhcp relay information trusted`).

   </details>
3. Quelle différence entre une iACL et la CoPP ?
   <details><summary>Réponse</summary>

   L'iACL filtre à l'interface d'entrée tout trafic destiné à l'infrastructure ; la CoPP limite le débit de ce qui atteint réellement le processeur, quelle que soit l'interface.

   </details>
4. Comment concevoir les classes d'une politique CoPP ?
   <details><summary>Réponse</summary>

   Par fonction (routage, gestion, supervision, ICMP, indésirable, reste), avec des débits mesurés en temps normal, en commençant par des actions de transmission pour observer avant de jeter.

   </details>
5. uRPF strict ou lâche : lequel, où ?
   <details><summary>Réponse</summary>

   Strict sur les interfaces d'accès et les liens à chemin unique ; lâche sur les liens vers plusieurs opérateurs ; jamais strict là où le routage est asymétrique.

   </details>
6. Qu'est-ce qu'une vue CLI, et en quoi diffère-t-elle d'un niveau de privilège ?
   <details><summary>Réponse</summary>

   Une liste explicite de commandes autorisées, définie indépendamment des niveaux ; un niveau de privilège hérite de toutes les commandes des niveaux inférieurs.

   </details>

[Solution complète](../tome-4-objectif-ccie/4.10-securite-infrastructure/SOLUTION.md)

### 4.12 · [Migration sans coupure : EIGRP vers OSPF, retrait d'un cœur et procédure écrite](../tome-4-objectif-ccie/4.12-migration-sans-coupure/)

1. Comment migrer d'un IGP à un autre sans coupure ?
   <details><summary>Réponse</summary>

   Faire tourner le nouveau protocole en parallèle sans effet (distance plus haute), vérifier qu'il calcule les mêmes chemins, basculer par la distance, déplacer les redistributions, retirer l'ancien protocole une fois inutile.

   </details>
2. Pourquoi les deux protocoles doivent-ils choisir les mêmes chemins pendant la migration ?
   <details><summary>Réponse</summary>

   Pendant la bascule, deux routeurs voisins peuvent suivre deux protocoles différents : si leurs chemins diffèrent, des boucles transitoires apparaissent.

   </details>
3. Pourquoi les routes externes sont-elles le piège classique de ces migrations ?
   <details><summary>Réponse</summary>

   Leur distance (170 en EIGRP, 110 en OSPF) n'est pas dans le même ordre que celle des routes internes : une redistribution ajoutée trop tôt fait basculer les externes avant tout le reste.

   </details>
4. Comment retirer un routeur du chemin sans perte ?
   <details><summary>Réponse</summary>

   Le drainer : `max-metric router-lsa` en OSPF, `set-overload-bit` en IS-IS, `graceful-shutdown` en BGP, ou une métrique dégradée en EIGRP ; puis l'arrêter quand plus rien ne passe par lui.

   </details>
5. Que contient une bonne procédure de changement ?
   <details><summary>Réponse</summary>

   Prérequis, étapes précises, vérifications, critères d'arrêt, retours arrière, communication et clôture documentaire.

   </details>

[Solution complète](../tome-4-objectif-ccie/4.12-migration-sans-coupure/SOLUTION.md)

### 4.13 · [Haute disponibilité et convergence : HSRP rapide, BFD, LFA et BGP PIC](../tome-4-objectif-ccie/4.13-haute-disponibilite-convergence/)

1. Qu'est-ce que BFD, et pourquoi le préférer à des minuteurs de protocole réduits ?
   <details><summary>Réponse</summary>

   Un protocole de détection léger, indépendant des protocoles de routage, avec des intervalles de quelques dizaines de millisecondes, souvent traité en matériel ; un seul mécanisme pour tous les clients (OSPF, BGP, HSRP…), sans surcharger les protocoles de *hello* rapides.

   </details>
2. Comment fonctionnent les temporisations exponentielles de SPF ?
   <details><summary>Réponse</summary>

   Un premier délai court après un événement, puis un délai qui double à chaque événement rapproché jusqu'à un maximum, et qui revient au minimum après une période de calme.

   </details>
3. Qu'est-ce qu'un LFA, et quelle condition doit-il remplir ?
   <details><summary>Réponse</summary>

   Un voisin qui peut acheminer vers la destination sans renvoyer le paquet vers nous ; on l'installe à l'avance comme prochain saut de secours.

   </details>
4. Qu'est-ce que BGP PIC Edge, et que faut-il pour qu'il ait un chemin de secours ?
   <details><summary>Réponse</summary>

   L'installation à l'avance d'un chemin BGP de secours dans la table de transfert ; il faut qu'un chemin de secours soit annoncé (`advertise-best-external`, *add-path*, RD distincts en MPLS).

   </details>
5. Pourquoi un délai de préemption HSRP ?
   <details><summary>Réponse</summary>

   Pour qu'un routeur qui redémarre ne reprenne pas le rôle actif avant d'avoir son routage.

   </details>
6. Comment NSF/GR et BFD cohabitent-ils ?
   <details><summary>Réponse</summary>

   BFD détecte les pannes du plan de transfert ; GR traite les pannes du plan de contrôle ; sur un routeur redondant, BFD survit à la bascule de superviseur.

   </details>

[Solution complète](../tome-4-objectif-ccie/4.13-haute-disponibilite-convergence/SOLUTION.md)

### 4.22 · [Multicast : IGMP snooping et querier, filtres, PIM bidirectionnel, chemins multiples et PIMv6](../tome-4-objectif-ccie/4.22-multicast-l2-bidir-ipv6/)

1. Que fait IGMP snooping, et que se passe-t-il sur un VLAN sans routeur quand on l'active ?
   <details><summary>Réponse</summary>

   Il écoute les rapports et les requêtes IGMP pour n'envoyer un groupe multicast que vers les ports qui l'ont demandé (et vers les ports routeur). Sur un VLAN sans routeur, personne n'envoie de requêtes : les entrées expirent et le trafic est coupé. Il faut un querier, ou désactiver le snooping dans ce VLAN.

   </details>
2. À quoi sert le querier IGMP, et qui l'est par défaut ?
   <details><summary>Réponse</summary>

   Envoyer les requêtes générales qui font répondre les hôtes et entretiennent les tables (routeurs et switchs). Par défaut, c'est le routeur PIM du segment qui a la plus petite adresse IP ; sans routeur, un switch peut jouer ce rôle.

   </details>
3. Comment empêcher un poste de s'abonner à n'importe quel groupe, et comment empêcher qu'il en demande des milliers ?
   <details><summary>Réponse</summary>

   `ip igmp access-group` (quels groupes) et `ip igmp limit` (combien d'états) sur l'interface du routeur ; sur le switch, un profil de filtrage IGMP sur les ports d'accès, et le snooping.

   </details>
4. Quand choisir PIM bidirectionnel plutôt que PIM-SM ? Qu'est-ce qu'un DF ?
   <details><summary>Réponse</summary>

   Quand beaucoup de sources parlent à beaucoup de récepteurs sur les mêmes groupes (collaboration, marchés financiers) : un seul arbre partagé par groupe, pas d'états `(S,G)`, pas de registres. Le DF est le routeur élu sur chaque segment pour remonter le trafic vers le RP, sur la base de la métrique unicast vers le RP.

   </details>
5. Comment un routeur choisit-il son voisin RPF quand il a deux chemins de même coût ? Comment forcer un chemin pour le multicast seulement ?
   <details><summary>Réponse</summary>

   Par défaut, le voisin de plus haute adresse IP ; avec `ip multicast multipath`, un hachage de la source (et du groupe) répartit les flux. Pour forcer un chemin multicast sans toucher à l'unicast : `ip mroute`.

   </details>
6. Quelles différences entre le multicast IPv4 et IPv6 côté plan de contrôle (IGMP/MLD, RP, anycast RP) ?
   <details><summary>Réponse</summary>

   MLD remplace IGMP (dans ICMPv6, source de lien local), PIM s'active globalement sur toutes les interfaces, le RP peut être statique, BSR ou embarqué dans l'adresse du groupe, et l'anycast RP se fait en PIM natif (RFC 4610) sans MSDP.

   </details>

[Solution complète](../tome-4-objectif-ccie/4.22-multicast-l2-bidir-ipv6/SOLUTION.md)

## Parcours Métier

### M.01 · [Documenter un réseau : schémas, plans d'adressage, NetBox](../parcours-metier/m01-documenter-un-reseau/)

1. Tu arrives dans un réseau sans documentation. Par quoi commences-tu ?
   <details><summary>Réponse</summary>

   Je ne touche à rien. Je récupère ce qui existe (mots de passe, contrats, factures, anciens schémas), je trouve un point d'entrée, puis je découvre de proche en proche (CDP ou LLDP, routes, ARP, MAC, DHCP), en relevant tout dans des fichiers datés. Ensuite, schémas, plan d'adressage, liste des risques, et seulement alors des changements planifiés.

   </details>
2. Comment trouves-tu le port de switch où est branché un poste dont tu ne connais que l'adresse IP ?
   <details><summary>Réponse</summary>

   Adresse IP → MAC par la table ARP de la passerelle (ou le bail DHCP), puis la MAC de switch en switch avec `show mac address-table address`, jusqu'à un port d'accès. Si l'équipement est silencieux, un ping depuis la passerelle le réveille.

   </details>
3. Quelle différence entre un schéma physique et un schéma logique ? Que mets-tu dans chacun ?
   <details><summary>Réponse</summary>

   Le physique montre les équipements, les câbles et les ports (couches 1 et 2) ; le logique montre les sous-réseaux, les passerelles, le routage, les tunnels et le NAT (couche 3). Deux publics, deux questions.

   </details>
4. Que contient un bon plan d'adressage ?
   <details><summary>Réponse</summary>

   Les blocs par site, les sous-réseaux avec VLAN, passerelle, plage DHCP et serveur, les adresses fixes et ce qu'elles désignent, les liaisons, les adresses publiques, les conventions d'attribution.

   </details>
5. CDP ou LLDP ? Et faut-il les laisser activés partout ?
   <details><summary>Réponse</summary>

   CDP est propre à Cisco, LLDP est normalisé (IEEE 802.1AB) et multi-constructeur. Utiles à l'intérieur pour l'exploitation et la téléphonie ; à couper vers l'extérieur (opérateur, ports d'accès publics) parce qu'ils révèlent modèle, version et adressage.

   </details>
6. Pourquoi la documentation d'un réseau est-elle presque toujours fausse, et comment l'éviter ?
   <details><summary>Réponse</summary>

   Parce qu'elle est mise à jour après coup, à la main, quand on y pense. La parade : la mise à jour fait partie de la procédure de changement, une source de vérité (NetBox) d'où l'on déduit la configuration, et un contrôle automatique des écarts.

   </details>

[Solution complète](../parcours-metier/m01-documenter-un-reseau/SOLUTION.md)

### M.02 · [Gérer un changement : MOP, fenêtre de maintenance, retour arrière](../parcours-metier/m02-gerer-un-changement/)

1. Qu'est-ce qu'une MOP, et que contient une bonne MOP ?
   <details><summary>Réponse</summary>

   Une procédure pas à pas : prérequis, vérifications préalables (go / no go), étapes avec les commandes exactes **et** la vérification de chacune, vérifications finales, retour arrière avec ses commandes, son déclencheur et son heure limite, clôture (sauvegarde, documentation, compte rendu). Elle doit pouvoir être exécutée par un collègue.

   </details>
2. Comment migres-tu un réseau du routage statique vers OSPF sans coupure ?
   <details><summary>Réponse</summary>

   Activer OSPF partout (les routes statiques, distance 1, gardent la main), vérifier voisins et base, puis retirer les routes statiques une par une en vérifiant à chaque fois ; garder un accès hors bande pour les équipements dont on peut perdre l'accès.

   </details>
3. Qu'est-ce qui déclenche un retour arrière ? Qui décide ?
   <details><summary>Réponse</summary>

   Des critères écrits à l'avance : un test qui échoue sans cause trouvée dans un délai donné, ou l'heure limite qui garantit qu'il reste le temps de revenir en arrière. L'exécutant décide sur ces critères, sans débat ; on analyse après, à froid.

   </details>
4. Changement standard, normal, urgent : quelle différence ?
   <details><summary>Réponse</summary>

   Standard : à faible risque, répétitif, pré-approuvé (ajouter un VLAN d'accès, par exemple). Normal : évalué et approuvé avant exécution. Urgent : à faire tout de suite pour rétablir ou protéger le service, approuvé dans l'urgence et documenté après (vocabulaire ITIL 4, pratique « *change enablement* »).

   </details>
5. Comment fais-tu basculer automatiquement la sortie Internet d'un site entre deux opérateurs ? Quels sont les pièges ?
   <details><summary>Réponse</summary>

   Sonde IP SLA vers une cible chez l'opérateur principal, route par défaut suivie, route de secours de distance plus élevée, NAT par route-map selon l'interface de sortie. Pièges : la sonde qui part par le secours (route hôte), le NAT vers une seule adresse, les délais trop courts, les sessions en cours qui gardent leur traduction, et tout ce qui dépend de l'adresse de l'opérateur principal (ici, le VPN).

   </details>
6. Raconte un changement qui s'est mal passé. Qu'as-tu changé dans ta façon de faire ensuite ?
   <details><summary>Réponse</summary>

   Une histoire vraie, racontée avec la méthode STAR (module M.05), et qui se termine par un changement de pratique concret : répétition systématique, photo avant / après, heure limite respectée.

   </details>

[Solution complète](../parcours-metier/m02-gerer-un-changement/SOLUTION.md)

### M.03 · [Méthodologie de dépannage et gestion des tickets](../parcours-metier/m03-methodologie-depannage/)

1. Un utilisateur dit : « Internet ne marche pas. » Que fais-tu, dans l'ordre ?
   <details><summary>Réponse</summary>

   Je fais préciser : qui, depuis quand, quoi exactement (un site, une application, tout ?), qu'est-ce qui marche encore. Puis je teste moi-même depuis le poste ou un poste voisin : adresse et passerelle, résolution de noms, joignabilité d'une adresse IP externe, chemin (`traceroute`). La plupart des « Internet ne marche pas » sont un DNS, une adresse ou un site précis.

   </details>
2. Quelles méthodes de dépannage connais-tu, et quand utilises-tu chacune ?
   <details><summary>Réponse</summary>

   Descendante (de l'application vers le câble), ascendante (du câble vers l'application), par moitiés (couper le chemin ou le modèle OSI en deux), suivre le chemin (saut par saut), comparer (ce qui marche contre ce qui ne marche pas, ou la configuration contre une référence), chercher ce qui a changé. Le choix dépend du symptôme : un seul poste, plutôt ascendante ; une application, plutôt descendante ; « ici mais pas là », la comparaison.

   </details>
3. Différence entre un incident et un problème ? Donne un exemple.
   <details><summary>Réponse</summary>

   Un incident est une interruption ou une dégradation de service, qu'on rétablit au plus vite. Un problème est la cause, connue ou non, d'un ou plusieurs incidents, qu'on analyse pour l'éliminer. Ici : quatre incidents, un problème (accès partagé et absence de traçabilité).

   </details>
4. Comment priorises-tu dix tickets ouverts en même temps ?
   <details><summary>Réponse</summary>

   Impact (combien de personnes, quel service) et urgence (est-ce bloquant, est-ce que ça s'aggrave), une matrice de priorité, puis les liens entre tickets (une cause commune se traite une fois), et les tickets qui s'aggravent tout seuls en premier. Et je le dis : les demandeurs acceptent mieux d'attendre quand ils savent pourquoi.

   </details>
5. Comment prouves-tu qu'une panne est chez l'opérateur, et que mets-tu dans ton ticket ?
   <details><summary>Réponse</summary>

   En montrant que le paquet sort de mon réseau et que c'est l'opérateur qui le refuse ou le perd (`traceroute`, message d'erreur ICMP de son routeur), que cela se produit par plusieurs accès, et que le reste fonctionne. Ticket : contrat et accès, heure, symptôme précis, preuve rejouable, impact, contact.

   </details>
6. Tu trouves une modification de configuration que personne n'a annoncée. Que fais-tu ?
   <details><summary>Réponse</summary>

   Je ne l'annule pas en douce et je ne la garde pas en silence. Je cherche qui l'a faite et pourquoi (elle répond peut-être à un vrai besoin), j'évalue son risque, je reviens à l'état approuvé si elle pose problème, et je fais passer le besoin éventuel par une demande de changement. Puis je traite le problème : pourquoi a-t-elle été possible sans que personne le sache ?

   </details>

[Solution complète](../parcours-metier/m03-methodologie-depannage/SOLUTION.md)

### M.04 · [Exploitation et conformité : sauvegardes, audits, durcissement](../parcours-metier/m04-exploitation-conformite/)

1. Comment sauvegardes-tu les configurations de 200 équipements ? Et comment sais-tu que tes sauvegardes sont bonnes ?
   <details><summary>Réponse</summary>

   Un outil (script, Oxidized, RANCID ou la plateforme du constructeur) qui récupère chaque nuit les configurations, les historise (Git) et alerte en cas d'échec ou de changement non annoncé. Et des restaurations réelles, régulières et chronométrées : une sauvegarde qu'on n'a jamais restaurée n'est qu'une hypothèse.

   </details>
2. Qu'est-ce qu'une sauvegarde de configuration ne contient pas ?
   <details><summary>Réponse</summary>

   Les clés (RSA, certificats), les VLAN en mode VTP serveur, les fichiers locaux, les licences, l'image logicielle, l'état dynamique (tables, baux DHCP, voisinages). Et parfois des secrets, si l'outil les masque.

   </details>
3. Tu dois passer 50 équipements de Telnet à SSH, à distance. Comment fais-tu sans perdre l'accès ?
   <details><summary>Réponse</summary>

   Pilote d'abord. Ajouter avant de retirer (comptes, clés, SSH, puis restrictions), une connexion neuve à chaque étape, un filet (`reload in`, `revert timer`, console hors bande), puis un déploiement automatisé par petits lots, avec vérification par reconnexion et arrêt au premier échec.

   </details>
4. Quelle différence entre `enable password`, `enable secret`, et les types 5, 7, 8 et 9 ?
   <details><summary>Réponse</summary>

   `enable password` : en clair, ou en type 7 avec `service password-encryption` (réversible, ce n'est qu'un masquage). `enable secret` : haché ; type 5 (MD5, à éviter aujourd'hui), type 8 (PBKDF2-SHA256), type 9 (scrypt, recommandé). Même logique pour `username … password` contre `username … secret`.

   </details>
5. Comment réponds-tu à « qui a modifié ce switch hier soir ? »
   <details><summary>Réponse</summary>

   Journalisation des commandes (`archive log config`) envoyée en Syslog avec une heure NTP, comptes nominatifs (TACACS+ avec journalisation des commandes), et l'historique des sauvegardes pour voir le résultat. Sans cela, on ne peut que constater, pas expliquer.

   </details>
6. Qu'est-ce qu'un audit de conformité, et que fais-tu d'un écart qu'on ne peut pas corriger ?
   <details><summary>Réponse</summary>

   Comparer la configuration réelle à une politique écrite, règle par règle, avec une preuve pour chaque écart. Un écart qu'on ne peut pas corriger devient une exception : justifiée, acceptée par quelqu'un qui en a l'autorité, et revue à date fixe.

   </details>

[Solution complète](../parcours-metier/m04-exploitation-conformite/SOLUTION.md)
