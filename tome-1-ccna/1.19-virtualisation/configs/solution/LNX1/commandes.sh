#!/usr/bin/env bash
# Lab 1.19 - recapitulatif des commandes de la solution (a lire, pas a lancer d'un bloc)

# Partie 3 : premier conteneur et publication d'un port
docker run --rm hello-world
docker run -d --name web -p 8080:80 nginx
docker ps
docker exec -it web sh -c 'hostname; cat /etc/os-release | head -2; ip addr 2>/dev/null || cat /proc/net/fib_trie | head'
ip -br link                        # docker0 et une interface vethXXXX par conteneur
bridge link                        # la veth du conteneur est un port du pont docker0
docker inspect -f '{{.NetworkSettings.IPAddress}}' web
sudo iptables -t nat -L -n -v      # MASQUERADE (sortie) et DNAT 8080 -> 172.17.0.2:80 (entree)

# Partie 4 : reseau defini par l'utilisateur
docker network create --subnet 10.200.0.0/24 lab-net
docker run -d --name a1 --network lab-net alpine sleep 1d
docker run -d --name a2 --network lab-net alpine sleep 1d
docker exec a1 ping -c 2 a2        # resolution par le DNS integre de Docker (127.0.0.11)
docker exec a1 ping -c 2 -W 1 172.17.0.2 || echo "isole du reseau bridge par defaut"

# Partie 5 : ce que fait Docker, a la main
sudo ip netns add boite
sudo ip link add veth-hote type veth peer name veth-boite
sudo ip link set veth-boite netns boite
sudo ip addr add 10.99.0.1/24 dev veth-hote && sudo ip link set veth-hote up
sudo ip netns exec boite ip addr add 10.99.0.2/24 dev veth-boite
sudo ip netns exec boite ip link set veth-boite up
sudo ip netns exec boite ip link set lo up
sudo ip netns exec boite ping -c 2 10.99.0.1
sudo ip netns exec boite ip route      # une table de routage a part
sudo ip netns exec boite ss -tlnp      # des sockets a part

# Nettoyage
docker rm -f web a1 a2; docker network rm lab-net
sudo ip netns del boite; sudo ip link del veth-hote 2>/dev/null || true
