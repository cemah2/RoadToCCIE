# Solution · Lab 3.26 · Supervision : LibreNMS, SNMPv3, Syslog et alertes

> Sorties abrégées, données à titre indicatif. Les écrans de LibreNMS changent d'une version à l'autre.

## Partie 1 : raccorder le parc

### Tâche 1

```
ip access-list standard SNMP-SUPERVISION
 permit host 10.0.99.20
 deny   any log
snmp-server view NETCORP-VUE iso included
snmp-server group SUPERVISION v3 priv read NETCORP-VUE access SNMP-SUPERVISION
snmp-server user librenms SUPERVISION v3 auth sha Snmp!NC2026 priv aes 128 Snmp!NC2026
snmp-server location Siege
snmp-server contact reseau@netcorp.lab
snmp-server ifindex persist

auto$ snmpwalk -v3 -l authPriv -u librenms -a SHA -A 'Snmp!NC2026' -x AES -X 'Snmp!NC2026' 10.255.0.1 sysDescr
SNMPv2-MIB::sysDescr.0 = STRING: Cisco IOS Software [IOSXE], Linux Software (X86_64BI_LINUX-ADVENTERPRISEK9-M), Version 17.15.1 ...
```

Les utilisateurs SNMPv3 sont stockés à part, avec des clés dérivées du mot de passe (localisées par `engineID`) : `show snmp user` les montre, pas la configuration. Conséquence pratique : une configuration sauvegardée puis rechargée ailleurs ne recrée pas l'utilisateur ; il faut le redéclarer (Ansible, ou la ligne ci-dessus). `ifindex persist` garde les index d'interfaces après un redémarrage : sans lui, les graphiques de LibreNMS pourraient changer d'interface.

### Tâche 2

```
auto$ sudo docker compose exec --user librenms librenms lnms device:add --v3 -l authPriv -u librenms \
      -a SHA -A 'Snmp!NC2026' -x AES -X 'Snmp!NC2026' 10.255.0.1
auto$ sudo docker compose exec --user librenms librenms lnms device:discover 10.255.0.1
auto$ sudo docker compose exec --user librenms librenms lnms device:poll 10.255.0.1
```

Découverts sans rien déclarer : système et version, ports (états, débits, erreurs), adresses, voisins LLDP et CDP, processus OSPF et voisins, capteurs (CPU, mémoire). La **loopback** reste joignable tant qu'un chemin existe vers le routeur : superviser une adresse d'interface physique ferait croire le routeur tombé quand seule cette interface l'est.

### Tâche 3

`lldp run` sur chaque équipement (`lldp run` existe aussi sur IOL-L2) : LibreNMS lit la table des voisins (MIB LLDP, et CDP) à chaque découverte et dessine les liens : la carte reflète ce que les équipements **voient**, pas une documentation.

## Partie 2 : journaux et interruptions

### Tâche 4

LibreNMS, *Global Settings* > *External* > *Syslog* : activer. Côté équipements (déjà présent depuis le lab 2.39 pour `logging host`) :

```
logging host 10.0.99.20
logging source-interface Loopback0
logging trap informational
service timestamps log datetime msec localtime
```

SW1 utilise `Vlan99` comme source. Le changement de configuration de R2 apparaît dans *Logs* > *Syslog* (filtre sur R2) et dans l'*Eventlog* de l'équipement (`%SYS-5-CONFIG_I`). Le journal porte l'adresse source : LibreNMS le rattache à l'équipement grâce à la loopback, déjà connue.

### Tâche 5

```
snmp-server trap-source Loopback0
snmp-server enable traps snmp linkdown linkup coldstart
snmp-server enable traps config
snmp-server enable traps ospf state-change
snmp-server host 10.0.99.20 version 3 priv librenms
```

L'interruption `linkDown` et le journal arrivent à la seconde, presque en même temps (tous deux poussés par le routeur) ; le sondage, lui, ne voit le changement qu'à son prochain passage (jusqu'à 5 minutes). LibreNMS peut déclencher un sondage immédiat à la réception d'une interruption.

## Partie 3 : alertes

### Tâche 6

*Alerts* > *Alert Transports* : courriel, serveur SMTP `10.0.99.20`, port 1025, sans authentification. Règles (bibliothèque de LibreNMS, ou constructeur) :

| Règle | Condition | Gravité |
|---|---|---|
| Équipement injoignable | `devices.status = 0` | Critique |
| Port d'infrastructure tombé | `ports.ifOperStatus = down` ET `ports.ifAdminStatus = up` ET `ports.ifAlias` commence par `Vers` | Critique |
| Voisin OSPF perdu | `ospf_nbrs.ospfNbrState != full` | Critique |

Coupure de R1 Ethernet0/1 : deux courriels dans Mailpit (port de R1, voisin OSPF de R1 et de R2), puis deux courriels de rétablissement. Filtrer les ports par leur description évite les alertes sur les ports d'accès des utilisateurs, qui tombent tous les soirs.

### Tâche 7

Pendant la maintenance (*Device* > *Maintenance*, ou *Alerts* > *Scheduled Maintenance*), les alertes de R2 sont calculées mais **pas envoyées**. Sans cela, chaque intervention planifiée réveille l'astreinte : au bout de quelques semaines, plus personne ne lit les alertes, y compris les vraies.

### Tâche 8

Une coupure de moins de 5 minutes entre deux sondages passe inaperçue (le port est revenu, seuls les compteurs d'erreurs ou l'*uptime* le trahissent). Les interruptions et Syslog signalent l'événement **à l'instant**, mais ne disent rien entre deux événements et peuvent se perdre (UDP). La télémétrie (lab 3.24) donne des mesures fines et continues, pour l'analyse de performance. Priorités : disponibilité des équipements et des liens d'infrastructure, voisins de routage, saturation des liens WAN, ressources (CPU, mémoire), alimentation et température, puis expiration des certificats et des licences.

## Réponses aux questions d'entretien

1. L'authentification des messages et le chiffrement (`authPriv`), des utilisateurs et des vues au lieu d'une communauté en clair.
2. Le sondage mesure régulièrement (tendances, graphiques) ; les interruptions et Syslog signalent les événements sur le moment.
3. Elle ne dépend d'aucune interface physique : elle reste joignable tant qu'un chemin existe.
4. Bonne : rare, liée à une action, avec le contexte pour agir. Mauvaise : fréquente, sans action possible, qu'on finit par ignorer.
5. Pour ne pas alerter sur les interventions prévues, et garder la confiance dans les alertes.
6. Sondage pour l'inventaire, la disponibilité et les tendances sur tout le parc ; télémétrie pour la précision et les volumes là où c'est nécessaire.
