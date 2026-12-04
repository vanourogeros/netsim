#!/bin/sh
# boot script for bad-1 (generated)
mkdir -p /run/gwos
for i in eth1 eth2; do
  n=0; while [ ! -e /sys/class/net/$i ] && [ $n -lt 300 ]; do sleep 0.2; n=$((n+1)); done
  ethtool -K $i tso off gso off gro off >/dev/null 2>&1
  ip link set dev $i mtu 1500
  tc qdisc replace dev $i root netem delay 1ms rate 100mbit limit 200
done
sysctl -qw net.ipv4.igmp_max_memberships=1024 net.ipv4.ip_forward=1 net.ipv4.conf.all.rp_filter=0 net.ipv4.conf.default.rp_filter=0
ip addr replace 10.255.0.14/32 dev lo
ip addr replace 172.16.8.1/24 dev eth1
ip addr replace 198.18.14.2/30 dev eth2
ip link set dev eth2 up
sh /etc/gwos/routes.sh
ip link del gre29 2>/dev/null; ip tunnel add gre29 mode gre local 198.18.14.2 remote 198.18.1.2 ttl 64
ip link set dev gre29 mtu 1476 up
ip addr replace 10.100.0.59/31 dev gre29
ip link del gre30 2>/dev/null; ip tunnel add gre30 mode gre local 198.18.14.2 remote 198.18.2.2 ttl 64
ip link set dev gre30 mtu 1476 up
ip addr replace 10.100.0.61/31 dev gre30
ip link del gre113 2>/dev/null; ip tunnel add gre113 mode gre local 198.18.14.2 remote 198.18.3.2 ttl 64
ip link set dev gre113 mtu 1476 up
ip addr replace 10.100.0.227/31 dev gre113
ip link del gre114 2>/dev/null; ip tunnel add gre114 mode gre local 198.18.14.2 remote 198.18.4.2 ttl 64
ip link set dev gre114 mtu 1476 up
ip addr replace 10.100.0.229/31 dev gre114
ip link del gre197 2>/dev/null; ip tunnel add gre197 mode gre local 198.18.14.2 remote 198.18.5.2 ttl 64
ip link set dev gre197 mtu 1476 up
ip addr replace 10.100.1.139/31 dev gre197
ip link del gre198 2>/dev/null; ip tunnel add gre198 mode gre local 198.18.14.2 remote 198.18.6.2 ttl 64
ip link set dev gre198 mtu 1476 up
ip addr replace 10.100.1.141/31 dev gre198
echo standalone > /run/gwos/ha_state
sh /etc/gwos/ha-apply.sh
pkill -x softflowd; sleep 0.2
softflowd -i 1:eth1 -n 192.168.250.1:2055 -v 5 -s 100 -t maxlife=15 -t expint=5 -t tcp=10 -t udp=10 -t icmp=10 -t general=10 -t tcp.fin=5 -t tcp.rst=5 -p /run/softflowd.eth1.pid -c /run/softflowd.eth1.ctl inbound
softflowd -i 2:eth2 -n 192.168.250.1:2055 -v 5 -s 100 -t maxlife=15 -t expint=5 -t tcp=10 -t udp=10 -t icmp=10 -t general=10 -t tcp.fin=5 -t tcp.rst=5 -p /run/softflowd.eth2.pid -c /run/softflowd.eth2.ctl inbound
true
