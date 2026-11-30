# LYO-SRV1 : configuration du serveur Linux

```bash
# Adresse fixe (adapter le nom de la connexion : nmcli con show)
sudo nmcli con mod "Wired connection 1" ipv4.method manual \
     ipv4.addresses 10.1.30.10/24 ipv4.gateway 10.1.30.254 ipv4.dns 198.51.100.53
sudo nmcli con up "Wired connection 1"

# Réception Syslog UDP 514 : décommenter dans /etc/rsyslog.conf
#   module(load="imudp")
#   input(type="imudp" port="514")
sudo systemctl restart rsyslog
tail -f /var/log/syslog
```
