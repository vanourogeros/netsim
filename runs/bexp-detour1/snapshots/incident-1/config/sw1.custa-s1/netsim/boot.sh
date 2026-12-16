#!/bin/sh
# boot script for sw1.custa-s1 (generated)
mkdir -p /run/gwos
for i in eth1 eth2; do
  n=0; while [ ! -e /sys/class/net/$i ] && [ $n -lt 300 ]; do sleep 0.2; n=$((n+1)); done
  ethtool -K $i tso off gso off gro off >/dev/null 2>&1
  tc qdisc replace dev $i root netem delay 1ms rate 100mbit limit 200
done
ip link set dev eth1 mtu 1496
ip link set dev eth2 mtu 1496
ip link add br0 type bridge 2>/dev/null; ip link set br0 up
ip link set eth1 master br0 up
ip link set eth2 master br0 up
ip link set br0 mtu 1496
true
