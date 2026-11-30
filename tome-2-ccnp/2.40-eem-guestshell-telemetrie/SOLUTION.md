# Solution · Lab 2.40 · Automatisation embarquée : EEM, Guest Shell et télémétrie

> Sorties abrégées, données à titre indicatif.

## Partie 1 : EEM sur R1

### Tâche 1

```
event manager applet DIAG-LIEN-R2
 description Collecte de diagnostics a la chute de Gi2
 event syslog pattern "Line protocol on Interface GigabitEthernet2, changed state to down"
 action 1.0 syslog priority warnings msg "EEM : lien vers R2 perdu, collecte des diagnostics"
 action 2.0 cli command "enable"
 action 3.0 cli command "show interfaces GigabitEthernet2 | redirect bootflash:diag-gi2.txt"
 action 4.0 cli command "show ip ospf neighbor | append bootflash:diag-gi2.txt"
 action 5.0 cli command "show logging | include GigabitEthernet2 | append bootflash:diag-gi2.txt"
 action 6.0 syslog priority notifications msg "EEM : diagnostics enregistres dans bootflash:diag-gi2.txt"

R1(config)# interface GigabitEthernet2
R1(config-if)#  shutdown
%LINEPROTO-5-UPDOWN: Line protocol on Interface GigabitEthernet2, changed state to down
%HA_EM-4-LOG: DIAG-LIEN-R2: EEM : lien vers R2 perdu, collecte des diagnostics
%HA_EM-5-LOG: DIAG-LIEN-R2: EEM : diagnostics enregistres dans bootflash:diag-gi2.txt

R1# more bootflash:diag-gi2.txt
GigabitEthernet2 is administratively down, line protocol is down
...
```

Rappel : dans EVE, éteindre un seul côté d'un lien ne fait pas tomber l'autre côté. Si tu éteins `Ethernet0/0` de R2, `GigabitEthernet2` de R1 reste *up* : seul OSPF finira par tomber (`%OSPF-5-ADJCHG … Down`). Un deuxième motif sur ce message rendrait l'applet utile dans les deux cas.

La collecte au **moment** de la panne est précieuse : quand l'équipe arrive, une heure plus tard, l'état a souvent changé.

### Tâche 2

```
file prompt quiet
event manager applet SAUVEGARDE-NUIT
 event timer cron cron-entry "0 2 * * *"
 action 1.0 cli command "enable"
 action 2.0 cli command "copy running-config bootflash:sauvegarde-nuit.cfg"
 action 3.0 syslog priority informational msg "EEM : configuration sauvegardee"
```

`copy` pose des questions (« Destination filename? »). Une applet ne peut pas y répondre sans `pattern` dans chaque action : `file prompt quiet` supprime ces questions. Pour tester sans attendre, on change temporairement `cron-entry "* * * * *"` (toutes les minutes), ou on crée une copie de l'applet avec `event none` et on la lance avec `event manager run`.

### Tâche 3

```
event manager applet GARDE-FOU-OSPF
 event cli pattern "clear ip ospf.*process" sync yes
 action 1.0 puts "Commande interdite par la politique NetCorp : ouvre un changement."
 action 2.0 syslog priority warnings msg "EEM : tentative de clear ip ospf process bloquee"
 action 3.0 set _exit_status "0"

R1# clear ip ospf process
Commande interdite par la politique NetCorp : ouvre un changement.
%HA_EM-4-LOG: GARDE-FOU-OSPF: EEM : tentative de clear ip ospf process bloquee
R1#
```

Pour la contourner : désactiver l'applet (`no event manager applet GARDE-FOU-OSPF`), ce qui laisse une trace dans le journal des modifications (lab 2.27). Ce n'est pas une sécurité contre un administrateur malveillant (l'autorisation TACACS+ des commandes, lab 2.28, l'est), mais un garde-fou contre l'erreur.

### Tâche 4

- `sync yes` : la commande tapée **attend** la fin de l'applet, qui décide si elle est exécutée (`_exit_status` = 1) ou non (0).
- `sync no` : l'applet s'exécute en parallèle, la commande est toujours exécutée (avec `skip yes`, elle est ignorée).
- Les actions `cli` s'exécutent dans une session VTY virtuelle qui démarre en mode utilisateur : `enable` donne le mode privilégié nécessaire aux commandes `show` complètes, `copy` et `configure terminal`.

## Partie 2 : EEM sur IOL (R2)

### Tâche 5

```
ip sla 10
 icmp-echo 10.255.0.1 source-interface Loopback0
 frequency 5
ip sla schedule 10 life forever start-time now
track 10 ip sla 10 reachability
 delay down 10 up 10
event manager applet R1-INJOIGNABLE
 event track 10 state down
 action 1.0 syslog priority errors msg "EEM : R1 (10.255.0.1) injoignable depuis 10 s"
 action 2.0 cli command "enable"
 action 3.0 cli command "show ip route 10.255.0.1"
 action 4.0 syslog priority errors msg "EEM : route vers R1 : $_cli_result"
event manager applet R1-REVENU
 event track 10 state up
 action 1.0 syslog priority notifications msg "EEM : R1 de nouveau joignable"

R2#
%TRACK-6-STATE: 10 ip sla 10 reachability Up -> Down
%HA_EM-3-LOG: R1-INJOIGNABLE: EEM : R1 (10.255.0.1) injoignable depuis 10 s
%HA_EM-3-LOG: R1-INJOIGNABLE: EEM : route vers R1 : % Subnet not in table
```

`$_cli_result` contient la sortie de la dernière action `cli`. Le délai de l'objet suivi évite de réagir à une perte de quelques paquets.

## Partie 3 : Guest Shell

### Tâche 6

```
iox
interface VirtualPortGroup0
 ip address 192.168.35.1 255.255.255.0
 no shutdown
app-hosting appid guestshell
 app-vnic gateway0 virtualportgroup 0 guest-interface 0
  guest-ipaddress 192.168.35.2 netmask 255.255.255.0
 app-default-gateway 192.168.35.1 guest-interface 0

R1# show iox-service
IOx Infrastructure Summary:
IOx service (CAF)    : Running
R1# guestshell enable
Guestshell enabled successfully
R1# guestshell
[guestshell@guestshell ~]$ cat /etc/redhat-release
CentOS Stream release 8
[guestshell@guestshell ~]$ python3 --version
Python 3.6.8
```

Le Guest Shell est un conteneur Linux (CentOS) hébergé par IOx. Sa version de Python est ancienne : un script écrit pour lui doit rester simple (pas de syntaxe récente).

### Tâche 7

```
[guestshell@guestshell ~]$ cat > /bootflash/guest-share/rapport.py      (coller le script, Ctrl+D)
[guestshell@guestshell ~]$ exit
R1# guestshell run python3 /bootflash/guest-share/rapport.py
Interfaces actives : 3 (GigabitEthernet1, GigabitEthernet2, Loopback0)
Voisins OSPF FULL  : 1
```

Le dossier `/bootflash/guest-share/` est partagé entre IOS (`bootflash:guest-share/`) et le conteneur. Le module `cli` envoie les commandes à IOS-XE (`cli()` renvoie la sortie, `clip()` l'affiche, `configure()` configure).

### Tâche 8

```
R1# event manager run RAPPORT
Interfaces actives : 3 (GigabitEthernet1, GigabitEthernet2, Loopback0)
Voisins OSPF FULL  : 1
```

Le script tourne **dans** le routeur : il fonctionne même si le réseau d'administration est coupé, réagit instantanément aux événements d'EEM, et n'a pas besoin d'identifiants. En contrepartie : Python ancien, ressources limitées, et un script de plus à maintenir et à déployer sur chaque équipement.

## Partie 4 : télémétrie

### Tâche 9

```
telemetry ietf subscription 101
 encoding encode-kvgpb
 filter xpath /process-cpu-ios-xe-oper:cpu-usage/cpu-utilization/five-seconds
 source-address 10.0.99.1
 stream yang-push
 update-policy periodic 1000
 receiver ip address 10.0.99.20 57000 protocol grpc-tcp

R1# show telemetry ietf subscription 101 receiver
Telemetry subscription receivers detail:
  Subscription ID: 101
  Address: 10.0.99.20
  Port: 57000
  Protocol: grpc-tcp
  Profile:
  Connection: 10
  State: Connected

lnx1$ telegraf --config telegraf-lab.conf
Cisco-IOS-XE-process-cpu-oper:cpu-usage/cpu-utilization,path=Cisco-IOS-XE-process-cpu-oper:cpu-usage/cpu-utilization,source=R1,subscription=101 five_seconds=3i 1764514821000000000
Cisco-IOS-XE-process-cpu-oper:cpu-usage/cpu-utilization,path=...,source=R1,subscription=101 five_seconds=2i 1764514831000000000
```

`update-policy periodic 1000` s'exprime en **centièmes de seconde** : 1 000 = 10 s.

### Tâche 10

```
Cisco-IOS-XE-interfaces-oper:interfaces/interface/statistics,name=GigabitEthernet2,source=R1,subscription=102 in_octets=1530422i,in_unicast_pkts=12811i,out_octets=1440190i,...
```

Pendant le *ping* continu, `in_unicast_pkts` et `out_unicast_pkts` augmentent d'environ le nombre de *pings* par intervalle de 30 s.

### Tâche 11

| | SNMP (interrogation) | Télémétrie |
|---|---|---|
| Qui parle en premier | Le superviseur interroge | L'équipement pousse (*dial-out*) ou le collecteur s'abonne (*dial-in*) |
| Fréquence | Quelques minutes (coût de l'interrogation) | Quelques secondes, ou à chaque changement |
| Données | MIB, souvent anciennes et incomplètes | Modèles YANG : tout ce que l'équipement sait |
| Coût | Une requête par variable, travail du processeur à chaque interrogation | Données préparées et envoyées en flux, encodage binaire efficace |

Un pic de trafic de 20 secondes disparaît dans une moyenne SNMP sur 5 minutes ; la télémétrie à 10 s le montre. Pour un tableau de bord : une base de séries temporelles (InfluxDB), des tableaux et des alertes (Grafana), la sécurité du flux (TLS) et plusieurs collecteurs (lab 3.24).

## Réponses aux questions d'entretien

1. Un moteur d'automatisation intégré à IOS. Événements : message Syslog, minuterie (cron, compte à rebours), commande tapée, objet suivi, compteur, SNMP, interface. Actions : commandes CLI, message Syslog, courriel, variables, conditions et boucles, lancement d'un script.
2. Un événement `cli pattern` en `sync yes`, et `set _exit_status "0"`.
3. Un conteneur Linux intégré à IOS-XE (IOx), avec Python et un module qui exécute des commandes IOS. Un script peut collecter, analyser, configurer, et être appelé par EEM.
4. *Dial-in* : le collecteur se connecte à l'équipement et s'abonne (NETCONF, gNMI). *Dial-out* : l'abonnement est configuré sur l'équipement, qui se connecte au collecteur.
5. Plus fréquente, plus complète (YANG), plus efficace, et adaptée à l'analyse automatique et aux pics courts.
6. Une applet qui déclenche l'événement qui la déclenche (boucle), une collecte trop fréquente qui charge le processeur, et des actions automatiques que personne ne retrouve : il faut documenter, journaliser chaque action et limiter les applets aux cas utiles.
