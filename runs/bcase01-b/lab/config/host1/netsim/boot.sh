#!/bin/sh
# boot script for host1 (generated)
mkdir -p /run/gwos
for i in eth1 eth2; do
  n=0; while [ ! -e /sys/class/net/$i ] && [ $n -lt 300 ]; do sleep 0.2; n=$((n+1)); done
  ethtool -K $i tso off gso off gro off >/dev/null 2>&1
  tc qdisc replace dev $i root netem delay 1ms rate 100mbit limit 200
done
ip link set dev eth1 mtu 1500
ip link set dev eth2 mtu 1500
ip addr replace 172.20.1.10/24 dev eth1
ip addr replace 172.21.1.10/24 dev eth2
sh /etc/gwos/routes.sh
true
