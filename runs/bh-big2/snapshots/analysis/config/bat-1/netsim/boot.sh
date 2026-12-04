#!/bin/sh
# boot script for bat-1 (generated)
mkdir -p /run/gwos
for i in eth1 eth2; do
  n=0; while [ ! -e /sys/class/net/$i ] && [ $n -lt 300 ]; do sleep 0.2; n=$((n+1)); done
  ethtool -K $i tso off gso off gro off >/dev/null 2>&1
  ip link set dev $i mtu 1500
  tc qdisc replace dev $i root netem delay 1ms rate 100mbit limit 200
done
sysctl -qw net.ipv4.igmp_max_memberships=1024 net.ipv4.ip_forward=1 net.ipv4.conf.all.rp_filter=0 net.ipv4.conf.default.rp_filter=0
ip addr replace 10.255.0.42/32 dev lo
ip addr replace 172.16.24.1/24 dev eth1
ip addr replace 198.18.42.2/30 dev eth2
ip link set dev eth2 up
sh /etc/gwos/routes.sh
ip link del gre85 2>/dev/null; ip tunnel add gre85 mode gre local 198.18.42.2 remote 198.18.1.2 ttl 64
ip link set dev gre85 mtu 1476 up
ip addr replace 10.100.0.171/31 dev gre85
ip link del gre86 2>/dev/null; ip tunnel add gre86 mode gre local 198.18.42.2 remote 198.18.2.2 ttl 64
ip link set dev gre86 mtu 1476 up
ip addr replace 10.100.0.173/31 dev gre86
ip link del gre169 2>/dev/null; ip tunnel add gre169 mode gre local 198.18.42.2 remote 198.18.3.2 ttl 64
ip link set dev gre169 mtu 1476 up
ip addr replace 10.100.1.83/31 dev gre169
ip link del gre170 2>/dev/null; ip tunnel add gre170 mode gre local 198.18.42.2 remote 198.18.4.2 ttl 64
ip link set dev gre170 mtu 1476 up
ip addr replace 10.100.1.85/31 dev gre170
ip link del gre253 2>/dev/null; ip tunnel add gre253 mode gre local 198.18.42.2 remote 198.18.5.2 ttl 64
ip link set dev gre253 mtu 1476 up
ip addr replace 10.100.1.251/31 dev gre253
ip link del gre254 2>/dev/null; ip tunnel add gre254 mode gre local 198.18.42.2 remote 198.18.6.2 ttl 64
ip link set dev gre254 mtu 1476 up
ip addr replace 10.100.1.253/31 dev gre254
echo standalone > /run/gwos/ha_state
sh /etc/gwos/ha-apply.sh
pkill -x softflowd; sleep 0.2
softflowd -i 1:eth1 -n 192.168.250.1:2055 -v 5 -s 100 -t maxlife=15 -t expint=5 -t tcp=10 -t udp=10 -t icmp=10 -t general=10 -t tcp.fin=5 -t tcp.rst=5 -p /run/softflowd.eth1.pid -c /run/softflowd.eth1.ctl inbound
softflowd -i 2:eth2 -n 192.168.250.1:2055 -v 5 -s 100 -t maxlife=15 -t expint=5 -t tcp=10 -t udp=10 -t icmp=10 -t general=10 -t tcp.fin=5 -t tcp.rst=5 -p /run/softflowd.eth2.pid -c /run/softflowd.eth2.ctl inbound
true
