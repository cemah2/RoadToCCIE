# LYO-SRV1 : configuration du serveur Linux (NetCorp 05, inchangée)

Les nœuds Linux ne reçoivent pas de configuration de démarrage dans EVE : on refait la configuration de NetCorp 02 (inchangée). LYO-SRV1 reçoit désormais aussi les journaux des équipements de Paris.

```bash
# Connexion liée à l'interface reliée à LYO-CORE1 (adapter : nmcli con show, ip -br link)
C="Wired connection 1"

# IPv4 fixe (inchangé depuis NetCorp 01) : la passerelle .254 est désormais l'adresse virtuelle HSRP
sudo nmcli con mod "$C" ipv4.method manual \
     ipv4.addresses 10.1.30.10/24 ipv4.gateway 10.1.30.254 ipv4.dns 198.51.100.53

# IPv6 : adresse fixe + routeur par défaut appris par les annonces (RA) des deux cœurs
sudo nmcli con mod "$C" ipv6.method auto ipv6.addresses 2001:db8:1:30::10/64
sudo nmcli con up "$C"

ip -br addr
ip -6 route              # route par défaut via fe80::2 et fe80::3 (les deux cœurs)

# Syslog UDP 514 : décommenter dans /etc/rsyslog.conf
#   module(load="imudp")
#   input(type="imudp" port="514")
sudo systemctl restart rsyslog
```
