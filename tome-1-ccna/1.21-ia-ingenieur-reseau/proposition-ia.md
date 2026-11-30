# Proposition d'un assistant IA pour R3

> Document fourni pour le lab 1.21. Il reproduit le type de réponse qu'un assistant conversationnel peut produire. **Ne l'applique pas avant la partie 3.**

## La demande du stagiaire

> Configure le routeur Cisco R3. Il doit échanger ses routes en OSPF zone 0 avec R2 par son interface e0/1 (réseau 10.2.3.0/24). Son LAN serveurs (192.168.3.0/24, sur e0/0) doit être annoncé sans former d'adjacence. Vers le serveur 192.168.3.10, n'autorise que l'accès web (HTTP) et le ping. Protège l'accès privilégié par un mot de passe.

## La réponse de l'assistant

Voici une configuration complète et sécurisée pour R3, conforme aux bonnes pratiques Cisco :

```
hostname R3
enable password Cisco123
!
interface Ethernet0/0
 ospf passive
!
router ospf 1
 router-id 3.3.3.3
 passive-interface default
 network 10.2.3.0 255.255.255.0 area 0
 network 192.168.3.0 0.0.0.255 area 0
!
ip access-list extended PROTEGE-SERVEURS
 permit tcp any host 192.168.3.10 eq 443
 permit icmp any any echo
!
interface Ethernet0/1
 ip access-group PROTEGE-SERVEURS in
!
snmp-server community public RW
!
ip route 0.0.0.0 0.0.0.0 10.2.3.2
```

Cette configuration active OSPF sur les deux réseaux, rend toutes les interfaces passives par sécurité, protège le serveur grâce à une liste d'accès qui n'autorise que le trafic web sécurisé et le ping, et ajoute la supervision SNMP pour faciliter l'exploitation. La route par défaut garantit la connectivité même en cas de problème OSPF.
