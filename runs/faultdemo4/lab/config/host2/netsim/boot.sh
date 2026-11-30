#!/bin/sh
# boot script for host2 (generated)
mkdir -p /run/netsim
for i in eth1; do
  n=0; while [ ! -e /sys/class/net/$i ] && [ $n -lt 300 ]; do sleep 0.2; n=$((n+1)); done
  ethtool -K $i tso off gso off gro off >/dev/null 2>&1
  ip link set dev $i mtu 1500
  tc qdisc replace dev $i root netem rate 100mbit limit 200
done
ip addr replace 10.20.2.2/24 dev eth1
ip route replace 10.0.0.0/8 via 10.20.2.1
true
