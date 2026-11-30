#!/bin/sh
# boot script for inet (generated)
mkdir -p /run/netsim
for i in eth1 eth2 eth3 eth4 eth5 eth6 eth7 eth8; do
  n=0; while [ ! -e /sys/class/net/$i ] && [ $n -lt 300 ]; do sleep 0.2; n=$((n+1)); done
  ethtool -K $i tso off gso off gro off >/dev/null 2>&1
  ip link set dev $i mtu 1500
  tc qdisc replace dev $i root netem delay 1ms rate 100mbit limit 200
done
sysctl -qw net.ipv4.ip_forward=1 net.ipv4.conf.all.rp_filter=0
ip addr replace 198.18.255.1/32 dev lo
ip addr replace 198.18.255.2/32 dev lo
ip addr replace 198.18.255.3/32 dev lo
ip addr replace 198.18.1.1/30 dev eth1
ip addr replace 198.18.2.1/30 dev eth2
ip addr replace 198.18.3.1/30 dev eth3
ip addr replace 198.18.4.1/30 dev eth4
ip addr replace 198.18.5.1/30 dev eth5
ip addr replace 198.18.6.1/30 dev eth6
ip addr replace 198.18.7.1/30 dev eth7
ip addr replace 198.18.7.5/30 dev eth8
true
