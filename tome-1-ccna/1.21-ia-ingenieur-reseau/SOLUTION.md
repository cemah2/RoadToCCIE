# Solution · Lab 1.21 · L'IA au service de l'ingénieur réseau

> Sorties abrégées, données à titre indicatif.

Configuration corrigée : [`R3.cfg`](configs/solution/R3.cfg). Script : [`anonymiser.sh`](configs/solution/anonymiser.sh).

## Partie 1 : notions

### Tâche 1

- **Intelligence artificielle** : l'ensemble des techniques qui font réaliser à une machine des tâches qui demandent habituellement de l'intelligence humaine.
- **Apprentissage automatique** : une partie de l'IA, où le système apprend des règles à partir de données plutôt qu'on les lui écrive.
- **Apprentissage profond** : de l'apprentissage automatique avec des réseaux de neurones à nombreuses couches.
- **IA générative** : des modèles qui produisent du contenu nouveau (texte, code, images).
- **LLM** : un modèle génératif de très grande taille, entraîné sur du texte, qui prédit la suite la plus probable d'un texte. Les assistants conversationnels reposent sur des LLM.

Chaque notion est incluse dans la précédente : IA ⊃ apprentissage automatique ⊃ apprentissage profond ⊃ LLM.

### Tâche 2

1. Apprentissage automatique (détection d'anomalies par rapport à une référence apprise). 2. Générative. 3. Apprentissage automatique (prévision de séries temporelles). 4. Générative. 5. Apprentissage automatique (regroupement, *clustering*). 6. Générative.

### Tâche 3

Une **hallucination** est une réponse fausse présentée avec assurance : commande inventée, option qui n'existe pas sur cette plateforme, valeur par défaut erronée, référence de document imaginaire. Le modèle produit un texte **plausible**, pas un texte **vérifié**.

Autres limites et risques :
- **Contexte manquant** : l'assistant ne connaît ni ton réseau, ni tes conventions, ni l'état de tes équipements.
- **Connaissances datées** ou mélangées entre plateformes et versions (IOS, IOS-XE, NX-OS, autres constructeurs).
- **Confidentialité** : ce qu'on colle dans un assistant public peut sortir de l'entreprise.
- **Excès de confiance** : un texte bien rédigé désarme la vigilance.
- **Excès de zèle** : ajouts non demandés qui changent le comportement ou la sécurité.

## Partie 2 : relire avant d'appliquer

### Tâche 4

| Ligne | Problème | Type |
|---|---|---|
| `enable password Cisco123` | Mot de passe en clair et faible. La demande impose un *enable secret* | Sécurité, conformité |
| `router-id 3.3.3.3` | Valide, mais contraire à la convention (Loopback0, `10.255.0.3`), et la Loopback0 n'est pas annoncée | Convention |
| `ospf passive` sous `Ethernet0/0` | **N'existe pas** (hallucination). L'interface passive se configure sous `router ospf` | Syntaxe |
| `passive-interface default` | Rend passives **toutes** les interfaces, y compris `e0/1`, le lien vers R2 : aucune adjacence ne peut se former. Le texte affirme le contraire (« par sécurité ») | Effet de bord |
| `network 10.2.3.0 255.255.255.0 area 0` | Masque de sous-réseau au lieu d'un masque générique. Les versions récentes d'IOS **le convertissent automatiquement** (`0.0.0.255` dans `show running-config`), d'anciennes versions non. Ça fonctionne ici, mais c'est une syntaxe à ne pas reproduire | Fragilité |
| `eq 443` | La demande dit **HTTP** (80). Le serveur n'écoute pas en HTTPS | Conformité |
| `permit icmp any any echo` | Plus large que demandé (vers n'importe quelle destination) | Conformité |
| ACL **entrante sur e0/1** | Elle filtre aussi le trafic de contrôle : les *hellos* OSPF de R2 sont refusés par le refus implicite (lab 1.09) | Effet de bord |
| `snmp-server community public RW` | **Non demandé**, et dangereux : communauté connue de tous, **en écriture**, sans ACL. N'importe qui peut modifier R3 | Sécurité |
| `ip route 0.0.0.0 0.0.0.0 10.2.3.2` | Non demandée, contraire à la règle. Elle masque les problèmes OSPF au lieu de les révéler | Conception |
| Le texte | « conforme aux bonnes pratiques », « sécurisée », « garantit la connectivité » : des affirmations fausses ou non vérifiables | Fiabilité |

## Partie 3 : tester en lab

### Tâche 5

```
R3(config)# interface Ethernet0/0
R3(config-if)# ospf passive
               ^
% Invalid input detected at '^' marker.

R3# show running-config | section router ospf
router ospf 1
 router-id 3.3.3.3
 passive-interface default
 network 10.2.3.0 0.0.0.255 area 0          <- masque converti par IOS
 network 192.168.3.0 0.0.0.255 area 0
R3# show ip ospf interface brief
Interface    PID   Area            IP Address/Mask    Cost  State Nbrs F/C
Et0/1        1     0               10.2.3.3/24        10    DR    0/0
Et0/0        1     0               192.168.3.254/24   10    DR    0/0
R3# show ip ospf neighbor
(vide)
```

Les deux interfaces sont dans OSPF, mais **passives** : R3 n'envoie aucun *hello* et n'a aucun voisin. Depuis PC1, rien ne répond : R1 n'a pas de route vers `192.168.3.0/24`, puisque R3 ne l'annonce à personne. La route statique de R3 ne sert que dans un sens.

Si on corrige seulement l'interface passive (`no passive-interface Ethernet0/1`), l'adjacence ne monte toujours pas : l'ACL entrante sur `e0/1` jette les *hellos* de R2. Chaque correction en révèle une autre. C'est pourquoi on teste **en lab**, et jamais directement en production.

### Tâche 6

```
R3(config)# no enable password
R3(config)# enable algorithm-type scrypt secret Enable!Lab
R3(config)# no snmp-server community public
R3(config)# no ip route 0.0.0.0 0.0.0.0 10.2.3.2
R3(config)# interface Ethernet0/1
R3(config-if)#  no ip access-group PROTEGE-SERVEURS in
R3(config)# no ip access-list extended PROTEGE-SERVEURS
R3(config)# no router ospf 1
R3(config)# router ospf 1
R3(config-router)#  router-id 10.255.0.3
R3(config-router)#  passive-interface Ethernet0/0
R3(config-router)#  network 10.2.3.0 0.0.0.255 area 0
R3(config-router)#  network 10.255.0.3 0.0.0.0 area 0
R3(config-router)#  network 192.168.3.0 0.0.0.255 area 0
R3(config)# ip access-list extended PROTEGE-SERVEURS
R3(config-ext-nacl)#  permit tcp any host 192.168.3.10 eq www
R3(config-ext-nacl)#  permit icmp any host 192.168.3.10 echo
R3(config-ext-nacl)#  deny ip any any log
R3(config)# interface Ethernet0/0
R3(config-if)#  ip access-group PROTEGE-SERVEURS out
```

```
R3# show ip ospf neighbor
Neighbor ID     Pri   State           Dead Time   Address         Interface
10.255.0.2        1   FULL/DR         00:00:37    10.2.3.2        Ethernet0/1

PC1> ping 192.168.3.10 -P 6 -p 80
Connect   80@192.168.3.10 seq=1 ttl=61 time=2.4 ms
PC1> ping 192.168.3.10 -P 6 -p 23
*10.2.3.3 tcp_seq=1 ttl=254 time=1.1 ms (ICMP type:3, code:13, Communication administratively prohibited)
```

On supprime puis recrée `router ospf 1` pour que le nouveau router-ID soit pris en compte sans `clear ip ospf process`. L'ACL **sortante** sur le LAN serveurs ne voit que le trafic **vers** les serveurs. Elle ne gêne ni OSPF, ni les réponses des serveurs, qui entrent par `e0/0`.

## Partie 4 : mieux demander

### Tâche 7 (exemple)

> **Contexte** : routeur Cisco IOL, IOS-XE 17.15. R3 a déjà Loopback0 `10.255.0.3/32`, `Ethernet0/1` `10.2.3.3/24` (vers R2, déjà configuré en OSPF processus 1, zone 0, router-ID `10.255.0.2`) et `Ethernet0/0` `192.168.3.254/24` (LAN serveurs, serveur web `192.168.3.10` en HTTP sur le port 80).
>
> **Objectif** : OSPF processus 1, zone 0, router-ID = adresse de Loopback0, adjacence avec R2 sur `Ethernet0/1` uniquement, Loopback0 et LAN serveurs annoncés, LAN serveurs passif. Vers `192.168.3.10`, n'autoriser que TCP 80 et les *echo* ICMP, tout autre trafic vers le LAN serveurs refusé et journalisé. *Enable secret* en scrypt.
>
> **Contraintes** : n'ajoute **aucune** commande non demandée (pas de SNMP, pas de route statique). L'ACL ne doit pas perturber OSPF. Utilise des masques génériques dans les commandes `network`. Si une information te manque, pose la question au lieu de supposer.
>
> **Format** : la configuration complète, commentée, puis la liste des commandes de vérification avec le résultat attendu pour chacune.

Une bonne demande donne le **contexte**, l'**objectif**, les **contraintes** (dont les interdits) et le **format** de réponse attendu. Demander les vérifications oblige l'assistant à expliciter ce que sa configuration est censée produire, et te donne de quoi la contrôler.

## Partie 5 : protéger les données

### Tâche 8

```
$ ./anonymiser.sh R1-lab-1.10.cfg
hostname <EQUIPEMENT>
enable secret <MASQUE>
username secours privilege 15 secret <MASQUE>
radius server RAD1
 address ipv4 192.168.100.10 auth-port 1812 acct-port 1813
 key <MASQUE>
```

Ce que le script **ne masque pas** et qui peut encore poser problème :
- les **adresses IP** (plan d'adressage interne, adresses publiques de l'entreprise) ;
- les **noms et descriptions** qui révèlent des clients, des sites ou des personnes (`description Lien vers la banque X`) ;
- les **noms d'utilisateurs** ;
- les commandes que le script ne connaît pas : autres constructeurs, nouvelles syntaxes.

Une anonymisation automatique **réduit** le risque, elle ne le supprime pas : on relit toujours le résultat. Et on respecte la politique de l'entreprise, qui peut interdire purement et simplement certains outils.

### Tâche 9

`write memory` (ou `copy running-config startup-config`) sur chaque équipement modifié, puis **Export CFG** dans EVE pour qu'un Wipe te rende cet état final.

## Réponses aux questions d'entretien

1. L'**apprentissage automatique** apprend à partir de données pour prédire, classer ou détecter (anomalies, prévisions). L'**IA générative** produit du contenu nouveau (texte, code) à partir d'une demande.
2. Détection d'anomalies dans le trafic ou la télémétrie, prévision de capacité, corrélation d'alarmes pour trouver la cause d'un incident, assistant qui résume des journaux ou propose un premier jet de configuration.
3. Je la **relis** (syntaxe, conformité à la demande, sécurité, effets de bord), je la **teste en lab**, je prépare la vérification et le retour arrière, puis je l'applique comme n'importe quelle modification, dans une fenêtre de changement.
4. Une réponse fausse mais plausible et affirmée. On s'en protège en vérifiant chaque commande (documentation officielle, aide contextuelle `?`, lab), en fournissant du contexte et en exigeant des vérifications.
5. Secrets (mots de passe, clés, communautés), configurations complètes non anonymisées, données personnelles, informations sur les clients, et tout ce que la politique de l'entreprise classe comme confidentiel.
6. L'IA automatise une partie du travail (premiers jets, recherche, synthèse). Elle augmente la valeur de ce qui reste humain : comprendre le besoin, concevoir, vérifier, décider et assumer la responsabilité d'un changement. Un ingénieur qui sait se servir de l'IA **et** la contrôler remplacera celui qui ne sait faire ni l'un ni l'autre.
