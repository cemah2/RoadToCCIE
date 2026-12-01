# Dossier réseau : <NOM DU SITE OU DE L'ENTREPRISE>

> Gabarit du Parcours Métier (module M.01). Remplace chaque `<…>` et supprime les sections qui ne s'appliquent pas. Un dossier réseau se lit en cinq minutes en cas d'urgence : les tableaux d'abord, les explications ensuite.

| | |
|---|---|
| **Version** | <1.0> du <date> |
| **Auteur** | <nom> |
| **Validé par** | <nom, fonction> |
| **Prochaine revue** | <date : au moins une fois par an, et après chaque changement important> |

## 1. En cas d'urgence

| Question | Réponse |
|---|---|
| Qui appeler pour le réseau ? | <astreinte, infogérant, horaires> |
| Opérateur principal | <nom, n° de contrat, n° de lien, comment ouvrir un ticket> |
| Opérateur de secours | <idem> |
| Où sont les sauvegardes des configurations ? | <serveur, chemin, fréquence> |
| Où sont les identifiants ? | <coffre-fort de mots de passe : jamais dans ce document> |
| Accès console de secours | <serveur de consoles, câble, emplacement de la baie> |

## 2. Vue d'ensemble

<Deux ou trois phrases : les sites, leur rôle, comment ils sont reliés, comment on sort sur Internet.>

### Schéma physique (couches 1 et 2)

<Équipements, ports, câbles, trunks et VLAN natifs, agrégats. Un équipement = un symbole, chaque lien porte les deux noms d'interface.>

### Schéma logique (couche 3)

<Sous-réseaux, passerelles, protocoles de routage, tunnels, NAT. Pas de câbles : des réseaux et des routeurs.>

## 3. Inventaire

| Nom | Rôle | Site / emplacement | Modèle | Version logicielle | N° de série | Adresse d'administration | Fin de support |
|---|---|---|---|---|---|---|---|
| <RTR-…> | <…> | <baie, U> | <…> | <…> | <…> | <…> | <…> |

## 4. Plan d'adressage

### Blocs alloués

| Bloc | Usage |
|---|---|
| <10.x.0.0/16> | <site …> |

### Sous-réseaux

| VLAN | Nom | Sous-réseau | Passerelle | DHCP (plage, serveur) | Adresses fixes |
|---|---|---|---|---|---|
| <10> | <…> | <…> | <…> | <…> | <…> |

### Liaisons et adresses publiques

| Liaison / usage | Sous-réseau | Côté A | Côté B |
|---|---|---|---|
| <…> | <…> | <…> | <…> |

## 5. Conventions

- **Noms d'équipements** : <ex. `TYPE-SITE[-RÔLE][n]` : RTR-SIEGE, SW-ETG1>
- **Descriptions d'interfaces** : <ex. `TYPE | VOISIN INTERFACE | précision`>
- **VLAN** : <plages réservées par usage>
- **Adresses** : <ex. passerelle en .1, équipements réseau de .2 à .9, réservations de .10 à .49>

## 6. Routage, filtrage et services

| Sujet | Mise en œuvre |
|---|---|
| Routage interne | <statique, OSPF aire 0…> |
| Sortie Internet | <route par défaut, NAT, bascule> |
| VPN | <type, extrémités, chiffrement> |
| DHCP / DNS / NTP | <serveurs> |
| Journalisation / supervision | <serveurs, outils> |
| Filtrage | <ACL, pare-feu : où et pourquoi> |

## 7. Points ouverts et risques connus

| Constat | Risque | Action proposée | Responsable | Échéance |
|---|---|---|---|---|
| <…> | <…> | <…> | <…> | <…> |

## 8. Historique

| Version | Date | Auteur | Modification |
|---|---|---|---|
| 1.0 | <…> | <…> | Création |
