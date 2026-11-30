# ISE : configuration de NetCorp 07

ISE se configure dans son interface web : cette fiche liste ce qu'il faut créer, dans l'ordre. Les écrans détaillés sont dans les labs [2.31](../../../../tome-2-ccnp/2.31-ise-premiers-pas/) (installation, TACACS+) et [2.32](../../../../tome-2-ccnp/2.32-dot1x-mab-ise/) (802.1X et MAB).

## 1. Installation (assistant en console)

| Paramètre | Valeur |
|---|---|
| Nom d'hôte | `ise` |
| Adresse | `10.1.30.20/24`, passerelle `10.1.30.254` |
| Domaine DNS | `netcorp.lab` |
| Serveur DNS | `198.51.100.53` (ISP1, qui héberge `ise.netcorp.lab`) |
| Serveur NTP | `10.1.255.1` (LYO-RTR1) |
| Fuseau horaire | `Europe/Paris` |
| Compte d'administration | `admin` / `NetCorp!2026` |

Compte environ une heure. Vérifie ensuite `show application status ise` : tous les services `running`.

## 2. Services

**Administration > System > Deployment** : sur le nœud `ise`, coche **Enable Device Admin Service** (TACACS+).

## 3. Équipements réseau (NAD)

**Administration > Network Resources > Network Device Groups** : sous **Location**, créer `Lyon`, `Paris`, `Agences` et, à l'étape 7, `Grenoble`.

**Network Devices** : un NAD peut couvrir un sous-réseau entier avec la même clé.

| Nom | Adresse IP / masque | Location | TACACS+ (`Tacacs!NC2026`) | RADIUS (`Radius!NC2026`) et CoA |
|---|---|---|---|---|
| `LYO-LOOPBACKS` | `10.1.255.0/24` | Lyon | Oui | Non |
| `LYO-GESTION` | `10.1.99.0/24` | Lyon | Oui | Oui |
| `PAR-LOOPBACKS` | `10.2.255.0/24` | Paris | Oui | Non |
| `PAR-GESTION` | `10.2.99.0/24` | Paris | Oui | Oui |
| `AGENCES` | `10.8.0.0/13` | Agences | Oui | Non |
| `PAR-FW1` | `10.2.250.38/32` | Paris | Oui | Non |
| `GRENOBLE` (étape 7) | `10.21.0.0/16` | Grenoble | Oui | Non |
| `GRE-RTR1` (étape 7) | `10.0.21.2/32` | Grenoble | Oui | Non |

Les routeurs de Grenoble passent par la NAT de GRE-RTR1 : ISE voit GRE-RTR2 et GRE-RTR3 en `10.21.255.2` et `10.21.255.3`, et GRE-RTR1 par son adresse d'interconnexion. L'adresse déclarée est l'adresse **source** des requêtes : Loopback0 pour les routeurs et les switchs L3 de Paris, Vlan99 pour les cœurs de Lyon et les switchs d'accès, `outside` pour le pare-feu.

## 4. Identités

**Administration > Identity Management > Groups > User Identity Groups** : `NET-ADMINS`, `NET-SUPPORT`, `NC-UTILISATEURS`, `NC-ADMIN-POSTES`.

**Identities > Users** :

| Utilisateur | Mot de passe | Groupe | Usage |
|---|---|---|---|
| `net.admin` | `NetAdmin!2026` | `NET-ADMINS` | Administration des équipements |
| `net.support` | `NetSupport!2026` | `NET-SUPPORT` | Support, lecture seule |
| `claire` | `Claire!2026` | `NC-UTILISATEURS` | 802.1X, VLAN 20 |
| `marc` | `Marc!2026` | `NC-ADMIN-POSTES` | 802.1X, VLAN 10 |

**Groups > Endpoint Identity Groups** : `NC-POSTES-ADMIN` (MAC de PC-ADM1) et `NC-POSTES` (MAC de PC-USR1 et PC-USR2). Les MAC se lisent sur les switchs (`show mac address-table interface Ethernet1/0`) ou dans *Live Logs* après une première tentative MAB.

## 5. Administration des équipements (TACACS+)

**Work Centers > Device Administration > Policy Elements** :

- *Shell Profiles* : `PROFIL-ADMIN` (*Default Privilege* et *Maximum Privilege* 15) ; `PROFIL-LECTURE` (1 et 1).
- *Command Sets* : `CMD-TOUT` (*Permit any command*) ; `CMD-LECTURE` : `Permit show .*`, `Permit ping .*`, `Permit traceroute .*`, `Permit exit`, `Permit terminal .*`.

**Device Admin Policy Sets** : un *policy set* `NetCorp`, condition `DEVICE:Location` *Starts with* `All Locations`, protocole par défaut.

| Règle d'autorisation | Condition | *Command Sets* | *Shell Profile* |
|---|---|---|---|
| `Administrateurs` | `IdentityGroup:Name EQUALS User Identity Groups:NET-ADMINS` | `CMD-TOUT` | `PROFIL-ADMIN` |
| `Support` | `IdentityGroup:Name EQUALS User Identity Groups:NET-SUPPORT` | `CMD-LECTURE` | `PROFIL-LECTURE` |
| `Default` | – | `DenyAllCommands` | `Deny All Shell Profile` |

## 6. Accès au réseau (RADIUS)

**Policy > Policy Elements > Results > Authorization Profiles** :

| Profil | Contenu |
|---|---|
| `VLAN-ADMIN` | `ACCESS_ACCEPT`, *VLAN* `10` |
| `VLAN-USERS` | `ACCESS_ACCEPT`, *VLAN* `20` |
| `VLAN-PARKING` | `ACCESS_ACCEPT`, *VLAN* `666` |
| `PermitAccess` | Profil prédéfini, sans VLAN |

**Policy > Policy Sets** : un *policy set* `Acces-filaire-NetCorp`, condition `Wired_802.1X OR Wired_MAB`.

- Authentification : `Dot1X` → `Internal Users` ; `MAB` → `Internal Endpoints`, avec *If User not found* = **CONTINUE**.
- Autorisation, dans cet ordre :

| Règle | Condition | Profil |
|---|---|---|
| `Paris-surveillance` | `DEVICE:Location CONTAINS Paris` | `PermitAccess` |
| `Postes-admin-8021X` | `Wired_802.1X` ET `IdentityGroup:Name EQUALS User Identity Groups:NC-ADMIN-POSTES` | `VLAN-ADMIN` |
| `Utilisateurs-8021X` | `Wired_802.1X` ET `IdentityGroup:Name EQUALS User Identity Groups:NC-UTILISATEURS` | `VLAN-USERS` |
| `Postes-admin-MAB` | `Wired_MAB` ET `IdentityGroup:Name EQUALS Endpoint Identity Groups:NC-POSTES-ADMIN` | `VLAN-ADMIN` |
| `Postes-MAB` | `Wired_MAB` ET `IdentityGroup:Name EQUALS Endpoint Identity Groups:NC-POSTES` | `VLAN-USERS` |
| `Default` | – | `VLAN-PARKING` |

La règle de Paris passe en premier : en mode surveillance, ISE journalise et autorise **sans** changer de VLAN.

## 7. Sauvegarde

**Administration > System > Backup & Restore** : un dépôt SFTP sur LYO-SRV1 (voir lab 2.31) et une sauvegarde de configuration après la recette.
