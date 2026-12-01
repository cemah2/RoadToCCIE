# Solution · Lab 0.03 · Analyser le trafic avec Wireshark

> Les adresses MAC et les numéros de séquence varient selon le lab : seules leur forme et leur logique comptent.

## Partie 1 : ARP

### Tâche 1
1. La requête ARP part vers **`ff:ff:ff:ff:ff:ff`** (diffusion) : PC1 ne connaît pas encore l'adresse MAC de 192.168.1.254 et demande à tout le segment « qui a 192.168.1.254 ? ».
2. *EtherType* **0x0806** pour ARP, **0x0800** pour IPv4 (0x86DD pour IPv6, 0x8100 pour une étiquette 802.1Q).
3. La réponse est en **unicast**, directement vers l'adresse MAC de PC1, qui figure dans la requête.

Pour la lecture, Wireshark affiche les 6 premiers caractères de l'adresse MAC sous forme de nom de constructeur (OUI) : les PC VPCS apparaissent souvent comme `Private_66:68:00`.

## Partie 2 : ce qui change à chaque saut

### Tâche 2

| Champ | Sur C2 (PC1 → R1) | Sur C3 (R1 → R2) |
|---|---|---|
| MAC source | PC1 | R1 e0/1 |
| MAC destination | R1 e0/0 | R2 e0/1 |
| IP source | 192.168.1.10 | 192.168.1.10 |
| IP destination | 10.255.0.2 | 10.255.0.2 |
| TTL | 64 | 63 |

À chaque saut, le routeur **décapsule la trame**, consulte sa table de routage avec l'adresse IP de destination, **décrémente le TTL** (et recalcule le checksum IP), puis **réencapsule** le paquet dans une nouvelle trame avec ses propres adresses MAC. Les adresses IP ne changent pas, sauf en cas de NAT (lab 1.08).

### Tâche 3
1. **TTL = 1** pour la première série de sondes, puis 2, puis 3…
2. R1 décrémente le TTL à 0, jette le paquet et renvoie un **ICMP Time-to-live exceeded (type 11, code 0)** à PC1, avec sa propre adresse comme source.
3. Chaque série de sondes a un TTL plus grand d'une unité, et le routeur à N sauts révèle son adresse par le message ICMP de type 11. La destination répond par un *echo reply* (sondes ICMP) ou un *port unreachable* (sondes UDP), et traceroute s'arrête.

## Partie 3 : TCP et telnet

### Tâche 4
1. Ouverture en trois temps :
   - R1 → R2 : `[SYN]` Seq=0 ;
   - R2 → R1 : `[SYN, ACK]` Seq=0 Ack=1 ;
   - R1 → R2 : `[ACK]` Seq=1 Ack=1.

   Wireshark affiche des numéros **relatifs**. Les vrais numéros initiaux sont aléatoires.
2. *Follow TCP Stream* affiche toute la session **en clair** : la bannière, le mot de passe `Telnet!Lab` (souvent avec chaque caractère en double, à cause de l'écho), puis les commandes et leurs résultats. N'importe qui sur le chemin peut lire tes identifiants.
3. Port de destination **TCP 23**. SSH utilise TCP 22.

## Partie 4 : trames de contrôle

### Tâche 5
1. **CDP** : `01:00:0c:cc:cc:cc` (multicast Cisco, partagé avec DTP et VTP). **STP** : `01:80:c2:00:00:00`, l'adresse IEEE. Sur un port d'accès, le switch n'émet que des BPDU au format IEEE pour le VLAN du port. Les BPDU PVST+ propriétaires (SSTP, `01:00:0c:cc:cc:cd`, une par VLAN avec l'identifiant du VLAN) n'apparaissent que sur les **trunks** : tu les verras en capturant le trunk du lab 1.01. Wireshark indique aussi la version : *Spanning Tree* (802.1D) ou *Rapid Spanning Tree*, selon le mode configuré sur SW1.
2. **CDP toutes les 60 s** (durée de validité de 180 s). **BPDU toutes les 2 s** (hello time).
3. Nom de l'équipement (`SW1`), port d'émission (`Ethernet0/0`), plateforme, version logicielle complète, capacités (switch, routeur), VLAN natif, duplex, adresses de management. C'est très utile pour documenter… et pour un attaquant : on désactive CDP vers les utilisateurs (lab 1.01).

## Partie 5 : boîte à outils

### Tâche 6
1. `ip.addr == 192.168.1.10`
2. `!(arp or cdp or stp)`
3. `icmp.type == 0`
4. `frame.len > 100`

Autres filtres utiles : `eth.addr == aa:bb:cc:00:01:00`, `tcp.port == 23`, `tcp.analysis.retransmission` (retransmissions : signe de pertes), `ip.ttl < 5`.

### Tâche 7

*Fichier → Enregistrer sous*, format **pcapng** (il garde les commentaires et les métadonnées d'interface ; le vieux format `pcap` les perd). Nomme le fichier avec le lab et la date : `0.03-arp-dhcp-2026-12-01.pcapng`. Pour n'enregistrer que les paquets filtrés : *Fichier → Exporter les paquets spécifiés*, « Tous les paquets affichés ».

## Réponses aux questions d'entretien

1. Adresse MAC de destination (6 octets), adresse MAC source (6 octets), EtherType (2 octets), puis les données et le FCS (4 octets, généralement absent des captures). En 802.1Q, une étiquette de 4 octets s'insère après l'adresse MAC source.
2. Les adresses **MAC** n'ont de sens que sur un segment : chaque routeur reconstruit la trame pour le segment suivant. Les adresses **IP** identifient les extrémités de bout en bout.
3. Il envoie des sondes avec un TTL croissant. Chaque routeur qui fait tomber le TTL à 0 renvoie un ICMP *Time exceeded*, ce qui révèle son adresse.
4. SYN (le client propose son numéro de séquence initial), SYN-ACK (le serveur accuse réception et propose le sien), ACK (le client confirme). La session est alors établie dans les deux sens.
5. Le **filtre de capture** (BPF) décide de ce qui est enregistré : on ne peut pas revenir en arrière. Le **filtre d'affichage** masque des paquets déjà capturés et peut être changé à volonté.
