# Solution · Lab 3.04 · FortiGate : SD-WAN à deux opérateurs et profils de sécurité

> Sorties abrégées, données à titre indicatif : la présentation varie selon la version de FortiOS.

## Partie 1 : le SD-WAN

### Tâche 1

Le socle contient une route statique par `port1` (indispensable pour activer la licence). Tant qu'elle existe, `port1` ne peut pas devenir membre : FortiOS refuse de modifier une interface **référencée** (route, politique, VIP…), avec un message indiquant l'entrée qui la cite. On supprime d'abord la route.

```
config router static
    delete 1
end
config system sdwan
    set status enable
    config zone
        edit "virtual-wan-link"
        next
    end
    config members
        edit 1
            set interface "port1"
            set zone "virtual-wan-link"
            set gateway 100.64.1.1
        next
        edit 2
            set interface "port2"
            set zone "virtual-wan-link"
            set gateway 100.64.2.1
            set cost 10
        next
    end
end
config router static
    edit 1
        set sdwan-zone "virtual-wan-link"
    next
end

FGT-BX # get router info routing-table all
S*      0.0.0.0/0 [1/0] via 100.64.1.1, port1, [1/0]
                  [1/0] via 100.64.2.1, port2, [1/0]
```

Une seule route statique (la licence en autorise trois) produit une route par défaut **par membre** : c'est le SD-WAN, et non la table de routage, qui choisit ensuite le lien de chaque session.

### Tâche 2

```
config firewall policy
    edit 1
        set name "LAN-vers-Internet"
        set srcintf "port3"
        set dstintf "virtual-wan-link"
        set srcaddr "LAN-BX"
        set dstaddr "all"
        set action accept
        set schedule "always"
        set service "ALL"
        set nat enable
        set logtraffic all
    next
end
```

La politique désigne la **zone** : elle reste valable quel que soit le lien choisi. Sans règle SD-WAN, la **règle implicite** répartit les sessions selon l'adresse source (`source-ip-based` par défaut) : un même poste sort toujours par le même lien.

```
FGT-BX # diagnose sys sdwan service
Service(65535): Address Mode(IPV4) flags=0x0
  Gen(1), TOS(0x0/0x0), Protocol(0: 1->65535), Mode(load-balance hash-mode=source-ip-based)
  Members(2):
    1: Seq_num(1 port1), alive, selected
    2: Seq_num(2 port2), alive, selected
```

### Tâche 3

```
config system sdwan
    config health-check
        edit "SLA-INTERNET"
            set server "198.51.100.1" "192.0.2.80"
            set protocol ping
            set interval 500
            set failtime 3
            set recoverytime 5
            set members 1 2
            config sla
                edit 1
                    set latency-threshold 100
                    set jitter-threshold 30
                    set packetloss-threshold 5
                next
            end
        next
    end
end

FGT-BX # diagnose sys sdwan health-check
Health Check(SLA-INTERNET):
Seq(1 port1): state(alive), packet-loss(0.000%) latency(1.204), jitter(0.311), ... sla_map=0x1
Seq(2 port2): state(alive), packet-loss(0.000%) latency(1.187), jitter(0.296), ... sla_map=0x1
```

`sla_map=0x1` : le membre respecte le SLA n° 1. Deux cibles évitent de déclarer un lien mort parce qu'**une** cible ne répond plus.

### Tâche 4

```
config system sdwan
    config service
        edit 1
            set name "Web-selon-SLA"
            set mode sla
            set protocol 6
            set start-port 80
            set end-port 80
            set src "LAN-BX"
            set dst "all"
            config sla
                edit "SLA-INTERNET"
                    set id 1
                next
            end
            set priority-members 1 2
        next
        edit 2
            set name "Ping-par-WAN2"
            set protocol 1
            set src "LAN-BX"
            set dst "all"
            set priority-members 2 1
        next
    end
end

FGT-BX # diagnose sys sdwan service
Service(1): Address Mode(IPV4) flags=0x200 ...
  Mode(sla), sla-compare-order
  Members(2):
    1: Seq_num(1 port1), alive, sla(0x1), cfg_order(0), selected
    2: Seq_num(2 port2), alive, sla(0x1), cfg_order(1), selected
Service(2): ...
  Mode(manual)
  Members(2):
    1: Seq_num(2 port2), alive, selected
    2: Seq_num(1 port1), alive, selected
```

Les règles sont évaluées **dans l'ordre**, comme des politiques ; la première qui correspond choisit le lien. En mode SLA, le premier membre de la liste **qui respecte le SLA** l'emporte ; en mode manuel, le premier membre vivant.

### Tâche 5

Avec `interval 500` et `failtime 3`, le membre 1 est déclaré mort après trois sondes perdues : environ 1,5 s, plus le temps que les sessions existantes soient réévaluées. Le *ping* (règle 2) ne bouge pas : il passait déjà par WAN2.

```
FGT-BX # diagnose sys sdwan health-check
Seq(1 port1): state(dead), packet-loss(100.000%) sla_map=0x0
Seq(2 port2): state(alive), ...
```

Au retour, `recoverytime 5` impose cinq sondes réussies avant de réutiliser le lien : on évite de basculer sans cesse sur un lien instable.

### Tâche 6

Avec 200 ms de délai, le membre 1 reste **vivant** mais ne respecte plus le SLA (`sla_map=0x0`, latence > 100 ms) : la règle 1 passe sur WAN2. La règle 2, en mode manuel, ne regarde pas le SLA : le *ping* garde WAN2, et repasserait sur WAN1 seulement si WAN2 mourait.

## Partie 2 : les profils de sécurité

### Tâche 7

```
config antivirus profile
    edit "AV-NETCORP"
        set feature-set flow
        config http
            set av-scan block
        end
    next
end
config firewall policy
    edit 1
        set utm-status enable
        set ssl-ssh-profile "certificate-inspection"
        set av-profile "AV-NETCORP"
    next
end
```

`curl` reçoit la page de remplacement du FortiGate au lieu du fichier ; le journal **Log & Report > Security Events > AntiVirus** indique `EICAR_TEST_FILE`, l'URL et le poste. Sans licence FortiGuard, le FortiGate utilise la base antivirus livrée avec le *firmware* : elle reconnaît EICAR, mais elle n'est jamais mise à jour.

- **Mode flux** : le FortiGate analyse le flux au passage, sans le mettre en mémoire ; faible latence, détection un peu moins complète.
- **Mode proxy** : le fichier est reconstitué puis analysé ; détection plus complète, latence et mémoire plus élevées.

### Tâche 8

```
config webfilter urlfilter
    edit 1
        set name "URL-NETCORP"
        config entries
            edit 1
                set url "*/interdit/*"
                set type wildcard
                set action block
            next
        end
    next
end
config webfilter profile
    edit "WEB-NETCORP"
        set feature-set flow
        config web
            set urlfilter-table 1
        end
    next
end
config firewall policy
    edit 1
        set webfilter-profile "WEB-NETCORP"
    next
end
```

Le filtre d'URL **statique** est local. Le filtrage **par catégories** (jeux, réseaux sociaux…) interroge les serveurs de notation de FortiGuard pour chaque site : sans abonnement, il n'a pas de réponse.

### Tâche 9

```
config firewall policy
    edit 1
        set ips-sensor "default"
        set application-list "default"
    next
end
```

La liste `default` **journalise** les applications reconnues. Pour bloquer SSH : **Security Profiles > Application Control**, *Application and Filter Overrides*, ajouter la signature `SSH` avec l'action **Block**. La session SSH vers SRV-EXT s'ouvre puis est coupée dès que l'application est reconnue (premiers paquets de l'échange SSH) : le contrôle applicatif identifie le **protocole**, pas le port.

### Tâche 10

En HTTPS, le fichier passe : avec `certificate-inspection`, le FortiGate ne lit que le certificat du serveur (nom, émetteur), pas le contenu chiffré. Pour voir le contenu, `deep-inspection` déchiffre la session avec un certificat du FortiGate que les postes doivent approuver (une autorité interne déployée sur le parc). La licence d'essai ne permet que le chiffrement faible et exclut cette inspection.

Un abonnement FortiGuard apporte : mises à jour antivirus et IPS, base applicative à jour, filtrage web et DNS par catégories, réputation des adresses (*Internet Services*), et le service *sandbox*.

## Réponses aux questions d'entretien

1. Zone : groupe logique de liens (cible des politiques et des routes) ; membre : une interface avec sa passerelle ; mesure SLA : sondes vers des cibles et seuils de qualité ; règle : quel trafic, quels membres, selon quel critère.
2. Elle répartit la charge entre les membres (par défaut selon l'adresse source), sans tenir compte de la qualité.
3. *Manual* : le premier membre vivant de la liste ; *best quality* : le meilleur selon un critère (latence, gigue, pertes) ; *lowest cost (SLA)* : le premier (ou le moins coûteux) qui respecte le SLA ; *maximize bandwidth* : répartition entre tous les membres qui respectent le SLA.
4. Flux : rapide et économe, analyse à la volée. Proxy : reconstitue les fichiers, plus complet (archives, contenus partiels), plus coûteux.
5. Parce que le contenu est chiffré entre le poste et le serveur : sans le déchiffrer (et donc sans une autorité approuvée par les postes), le pare-feu ne voit que l'enveloppe.
6. Mises à jour des signatures (antivirus, IPS, applications), filtrage web et DNS par catégories, réputation et *Internet Services*, *sandbox*, services de géolocalisation à jour.
