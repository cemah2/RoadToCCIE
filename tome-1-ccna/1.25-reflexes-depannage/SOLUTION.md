# Solution · Lab 1.25 · Réflexes de dépannage

Pour chaque panne : la ligne injectée, la **commande qui donnait la réponse en premier**, la correction, le test de preuve, et le réflexe à retenir. Le temps indiqué est celui d'un technicien qui a le réflexe ; au-delà de cinq minutes, le réflexe n'est pas encore acquis.

## Tâche 1 : les dix pannes

### Panne 01 · port d'accès dans le mauvais VLAN

- **Injecté** (SW2) : `interface Ethernet1/0` / `switchport access vlan 11`. Le VLAN 11 n'existe pas : IOS le crée, vide, et le port y est seul.
- **Première commande** : `show vlan brief` ou `show interfaces status` sur SW2 : `Et1/0` apparaît dans le VLAN 11.
- **Correction** : `switchport access vlan 10`. **Preuve** : `ip dhcp -r` sur PC1 → adresse en `10.1.10.x`, `ping 10.1.10.254`.
- **Réflexe** : *un seul poste, rien du tout* → le port (VLAN, état, port-security) avant toute autre chose. Temps cible : 1 min.

### Panne 02 · VLAN retiré du trunk

- **Injecté** (SW2) : `interface Ethernet0/1` / `switchport trunk allowed vlan 10,99` (le 20 a disparu).
- **Première commande** : `show interfaces trunk` sur SW2, lignes « VLANs allowed on trunk » et « VLANs in spanning tree forwarding state ».
- **Correction** : `switchport trunk allowed vlan 10,20,99` (ou `switchport trunk allowed vlan add 20`). **Preuve** : PC2 `ping 10.1.20.254`.
- **Réflexe** : *tout un VLAN tombe, les autres vont bien* → le trunk. Et toujours `add`, jamais la liste réécrite de tête. Temps cible : 1 min 30.

### Panne 03 · SVI éteinte

- **Injecté** (SW1) : `interface Vlan20` / `shutdown`.
- **Première commande** : `show ip interface brief | include Vlan` sur SW1 : `Vlan20 … administratively down`.
- **Correction** : `no shutdown`. **Preuve** : PC2 `ping 10.1.20.254` puis `ping 10.1.30.10`.
- **Réflexe** : *une adresse mais pas de passerelle* → `show ip interface brief` du routeur ou du switch L3, colonne Status. Temps cible : 1 min.

### Panne 04 · relais DHCP retiré

- **Injecté** (SW1) : `interface Vlan10` / `no ip helper-address 10.1.0.1`.
- **Première commande** : `show ip interface Vlan10 | include Helper` sur SW1 (« Helper address is not set »). `debug ip dhcp server packet` sur R1 montre qu'aucune requête n'arrive.
- **Correction** : `ip helper-address 10.1.0.1`. **Preuve** : PC3 `ip dhcp -r` → adresse en `10.1.10.x`.
- **Réflexe** : *les nouveaux postes n'ont rien, les anciens fonctionnent* → DHCP ; *le serveur est dans un autre réseau* → le relais sur la SVI du VLAN concerné. Temps cible : 2 min.

### Panne 05 · interface OSPF passive

- **Injecté** (R1) : `router ospf 1` / `passive-interface Ethernet0/0`. R1 cesse d'envoyer des hellos ; 40 s plus tard SW1 déclare le voisin mort et perd `O*E2 0.0.0.0/0`.
- **Première commande** : `show ip route 0.0.0.0` sur SW1 (« % Network not in table »), puis `show ip ospf neighbor` (vide) et, sur R1, `show ip ospf interface brief` : `Et0/0` en état `DOWN`/aucun voisin, ou `show ip ospf interface Ethernet0/0` qui dit « No Hellos (Passive interface) ».
- **Correction** : `no passive-interface Ethernet0/0`. **Preuve** : `show ip ospf neighbor` sur SW1 → `FULL`, la route par défaut revient, PC1 `ping 198.51.100.1`.
- **Réflexe** : *tout le site perd Internet d'un coup, « depuis une minute »* → la route par défaut de SW1 et son voisin OSPF ; un délai de 40 s après l'incident sent le **dead timer**. Temps cible : 2 min.

### Panne 06 · `ip nat inside` retiré

- **Injecté** (R1) : `interface Ethernet0/0` / `no ip nat inside`.
- **Première commande** : `show ip nat statistics` sur R1 : la ligne « Inside interfaces » est vide ; `show ip nat translations` reste vide pendant un ping de PC1. Avant cela, `show ip route 0.0.0.0` sur SW1 (présente) et `ping 198.51.100.1` depuis R1 (succès) ont éliminé le routage.
- **Correction** : `ip nat inside`. **Preuve** : `show ip nat translations` montre l'entrée `icmp`, PC1 `ping 198.51.100.1`.
- **Réflexe** : *le routeur sort, les postes non* → NAT ; la commande `show ip nat statistics` donne en un écran les interfaces, la liste et le nombre de traductions. Temps cible : 2 min.

### Panne 07 · ACL de retour sans `echo-reply`

- **Injecté** (R1) : `ip access-list extended FROM-INTERNET` / `no permit icmp any any echo-reply`.
- **Première commande** : `show access-lists FROM-INTERNET` sur R1 : les compteurs de `deny ip any any log` montent à chaque ping, et le journal (`show logging`) liste des `ICMP` refusés de `198.51.100.1` vers `203.0.113.2`.
- **Correction** : `permit icmp any any echo-reply` (dans la liste, avant le `deny`, avec un numéro de séquence si besoin : `15 permit icmp any any echo-reply`). **Preuve** : PC1 `ping 198.51.100.1`.
- **Réflexe** : *une application marche, une autre non, sur le même chemin* → filtrage, et le ping n'est pas la vérité : « le web marche donc le réseau marche ». Le message à l'équipe : ce n'est pas une panne de connectivité, mais une règle. Temps cible : 2 min.

### Panne 08 · route par défaut vers un prochain saut inexistant

- **Injecté** (R1) : `no ip route 0.0.0.0 0.0.0.0 203.0.113.1` / `ip route 0.0.0.0 0.0.0.0 203.0.113.5`. Le prochain saut est dans le sous-réseau de `Et0/1`, donc la route s'installe, mais ARP pour `.5` ne répond jamais.
- **Première commande** : `show ip route 0.0.0.0` sur R1 : `via 203.0.113.5`. Compare au plan d'adressage ; `ping 203.0.113.5` échoue, `show ip arp` montre `Incomplete`.
- **Correction** : `no ip route 0.0.0.0 0.0.0.0 203.0.113.5` puis `ip route 0.0.0.0 0.0.0.0 203.0.113.1`. **Preuve** : R1 puis PC1 `ping 198.51.100.1`.
- **Réflexe** : *même le routeur ne sort pas* → sa route par défaut et la joignabilité du prochain saut (`show ip cef 0.0.0.0/0`, `show ip arp`). Une route « présente » n'est pas une route « qui marche ». Temps cible : 1 min 30.

### Panne 09 · pool DHCP entièrement exclu

- **Injecté** (R1) : `ip dhcp excluded-address 10.1.20.1 10.1.20.254`.
- **Première commande** : `show ip dhcp pool VLAN20-RH` sur R1 : « Excluded addresses » couvre tout, aucune adresse libre ; `show ip dhcp server statistics` compte des `DHCPNAK` ou des DISCOVER sans OFFER. Le relais est hors de cause (la compta obtient des adresses par le même chemin).
- **Correction** : `no ip dhcp excluded-address 10.1.20.1 10.1.20.254` (la plage légitime `10.1.20.200 10.1.20.254` reste). **Preuve** : PC2 `ip dhcp -r`.
- **Réflexe** : *un seul VLAN sans adresse, le relais est le même que pour les autres* → le pool lui-même (`show ip dhcp pool`, `show ip dhcp conflict`, `show ip dhcp binding`). Temps cible : 2 min 30.

### Panne 10 · adresse de passerelle changée

- **Injecté** (SW1) : `interface Vlan30` / `ip address 10.1.30.253 255.255.255.0`. Les postes atteignent toujours le VLAN 30 (SW1 route, ARP pour `.10` fonctionne), mais SRV1 renvoie ses réponses vers `10.1.30.254`, qui n'existe plus.
- **Première commande** : `show arp` sur SRV1 : `10.1.30.254 … Incomplete`. Puis `show ip interface brief | include Vlan30` sur SW1 et le plan d'adressage.
- **Correction** : `ip address 10.1.30.254 255.255.255.0`. **Preuve** : PC1 `ping 10.1.30.10`.
- **Réflexe** : *un hôte injoignable « sans qu'on y ait touché »* → vérifier **les deux sens** : le paquet arrive-t-il (sniffer, `debug ip icmp` sur SRV1) et la réponse sait-elle repartir (passerelle, ARP) ? Comparer les adresses au plan, caractère par caractère. Temps cible : 2 min 30.

## Tâche 2 : le tableau des réflexes

| Symptôme | Première commande | Couche |
|---|---|---|
| Un seul poste, rien du tout | `show interfaces status` / `show vlan brief` sur le switch d'accès | Accès |
| Tout un VLAN sur un switch d'accès, les autres vont bien | `show interfaces trunk` | Trunk |
| Adresse OK, passerelle injoignable | `show ip interface brief` sur la passerelle | SVI / interface |
| Les nouveaux postes n'ont pas d'adresse, les anciens fonctionnent | `show ip interface Vlan X \| include Helper`, puis `show ip dhcp pool` | DHCP (relais, puis pool) |
| Tout le site perd Internet, « depuis une minute » | `show ip route 0.0.0.0` sur le cœur, `show ip ospf neighbor` | Routage dynamique |
| Le routeur sort, les postes non | `show ip nat statistics` / `show ip nat translations` | NAT |
| Une application passe, une autre non, même chemin | `show access-lists` (compteurs), `show logging` | Filtrage |
| Même le routeur ne sort pas | `show ip route 0.0.0.0`, `show ip arp` (prochain saut) | Route par défaut |
| Un hôte injoignable sans changement de son côté | `show arp` sur l'hôte, adresse de sa passerelle comparée au plan | Retour du trafic |

Et la règle qui précède toutes les autres : **qui est touché ?** Un poste, un VLAN, un site, une application. La réponse désigne la couche avant la première commande.

## Tâche 3 : la reprise

Pas de solution : note la date de la reprise dans le [suivi de progression](../../docs/suivi-progression.md) et compare les temps. Une panne trouvée en moins de deux minutes à la reprise est acquise.

## Réponses aux questions d'entretien

1. *Depuis quand ? Qu'est-ce qui marche encore ? Êtes-vous le seul ?* La première situe un changement, la deuxième isole la couche (adresse ? passerelle ? interne ? externe ?), la troisième donne le périmètre (poste, VLAN, site). Trois réponses, et l'on sait déjà où regarder.
2. `show ip nat translations` pendant un test : des entrées apparaissent, le NAT traduit ; aucune entrée alors que `show ip route` connaît la destination et que le routeur lui-même sort, le NAT ne voit pas le trafic (interface `inside`/`outside` manquante, ACL de la règle). `show ip nat statistics` résume tout en un écran.
3. Le chemin aller-retour fonctionne pour le TCP ; seul l'ICMP est filtré quelque part (ACL de retour sans `echo-reply`, pare-feu, politique du serveur distant). Ce n'est pas une panne, et le ping n'est pas un test de service. Réponse : « le réseau achemine ; voici la règle qui bloque le ping, voulez-vous que je l'ouvre ? »
4. Les postes gardent leur bail (souvent 8 jours, renouvelé à la moitié) et ne redemandent rien : la panne ne touche que les renouvellements qui échouent et les nouveaux arrivants. Elle apparaît le lundi matin, après les redémarrages du week-end.
5. SVI éteinte : les postes ont une adresse (bail existant) et pingent entre eux dans le VLAN, mais pas la passerelle ni au-delà ; le trunk porte toujours le VLAN. VLAN retiré du trunk : les postes du switch d'accès ne joignent plus rien hors de leur switch, pas même la passerelle, et le DHCP échoue aussi ; les postes du même VLAN sur le switch de distribution fonctionnent.
6. Cause réelle (pas « redémarré »), modification faite, test de preuve et son résultat, durée, et la première commande passée : relue à froid, elle dit si le diagnostic a été direct ou hésitant, et c'est elle que l'équipe réutilisera dans sa checklist de premier niveau.
