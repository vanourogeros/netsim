#!/bin/sh
# boot script for host2 (generated)
mkdir -p /run/netsim
for i in eth1 eth2; do
  n=0; while [ ! -e /sys/class/net/$i ] && [ $n -lt 300 ]; do sleep 0.2; n=$((n+1)); done
  ethtool -K $i tso off gso off gro off >/dev/null 2>&1
  ip link set dev $i mtu 1500
  tc qdisc replace dev $i root netem delay 1ms rate 100mbit limit 200
done
ip link add br0 type bridge 2>/dev/null; ip link set br0 up
ip link set eth1 master br0 up
ip link set eth2 master br0 up
ip addr replace 172.16.2.10/24 dev br0
ip route replace 172.16.0.0/12 via 172.16.2.1
true
