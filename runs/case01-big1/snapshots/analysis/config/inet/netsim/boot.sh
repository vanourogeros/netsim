#!/bin/sh
# boot script for inet (generated)
mkdir -p /run/gwos
for i in eth1 eth2 eth3 eth4 eth5 eth6 eth7 eth8 eth9 eth10 eth11 eth12 eth13 eth14 eth15 eth16 eth17 eth18 eth19 eth20 eth21 eth22 eth23 eth24 eth25 eth26 eth27 eth28 eth29 eth30 eth31 eth32 eth33 eth34 eth35 eth36 eth37 eth38 eth39 eth40 eth41 eth42 eth43 eth44 eth45 eth46 eth47 eth48 eth49 eth50; do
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
ip addr replace 198.18.8.1/30 dev eth9
ip addr replace 198.18.9.1/30 dev eth10
ip addr replace 198.18.10.1/30 dev eth11
ip addr replace 198.18.11.1/30 dev eth12
ip addr replace 198.18.12.1/30 dev eth13
ip addr replace 198.18.13.1/30 dev eth14
ip addr replace 198.18.14.1/30 dev eth15
ip addr replace 198.18.15.1/30 dev eth16
ip addr replace 198.18.16.1/30 dev eth17
ip addr replace 198.18.17.1/30 dev eth18
ip addr replace 198.18.18.1/30 dev eth19
ip addr replace 198.18.19.1/30 dev eth20
ip addr replace 198.18.20.1/30 dev eth21
ip addr replace 198.18.21.1/30 dev eth22
ip addr replace 198.18.22.1/30 dev eth23
ip addr replace 198.18.23.1/30 dev eth24
ip addr replace 198.18.24.1/30 dev eth25
ip addr replace 198.18.25.1/30 dev eth26
ip addr replace 198.18.26.1/30 dev eth27
ip addr replace 198.18.27.1/30 dev eth28
ip addr replace 198.18.28.1/30 dev eth29
ip addr replace 198.18.29.1/30 dev eth30
ip addr replace 198.18.30.1/30 dev eth31
ip addr replace 198.18.31.1/30 dev eth32
ip addr replace 198.18.32.1/30 dev eth33
ip addr replace 198.18.33.1/30 dev eth34
ip addr replace 198.18.34.1/30 dev eth35
ip addr replace 198.18.35.1/30 dev eth36
ip addr replace 198.18.36.1/30 dev eth37
ip addr replace 198.18.37.1/30 dev eth38
ip addr replace 198.18.38.1/30 dev eth39
ip addr replace 198.18.39.1/30 dev eth40
ip addr replace 198.18.40.1/30 dev eth41
ip addr replace 198.18.41.1/30 dev eth42
ip addr replace 198.18.42.1/30 dev eth43
ip addr replace 198.18.43.1/30 dev eth44
ip addr replace 198.18.44.1/30 dev eth45
ip addr replace 198.18.45.1/30 dev eth46
ip addr replace 198.18.46.1/30 dev eth47
ip addr replace 198.18.47.1/30 dev eth48
ip addr replace 198.18.48.1/30 dev eth49
ip addr replace 198.18.49.1/30 dev eth50
true
