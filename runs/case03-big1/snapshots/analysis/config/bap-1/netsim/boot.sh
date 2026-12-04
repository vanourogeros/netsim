#!/bin/sh
# boot script for bap-1 (generated)
mkdir -p /run/gwos
for i in eth1 eth2; do
  n=0; while [ ! -e /sys/class/net/$i ] && [ $n -lt 300 ]; do sleep 0.2; n=$((n+1)); done
  ethtool -K $i tso off gso off gro off >/dev/null 2>&1
  ip link set dev $i mtu 1500
  tc qdisc replace dev $i root netem delay 1ms rate 100mbit limit 200
done
sysctl -qw net.ipv4.igmp_max_memberships=1024 net.ipv4.ip_forward=1 net.ipv4.conf.all.rp_filter=0 net.ipv4.conf.default.rp_filter=0
ip addr replace 10.255.0.35/32 dev lo
ip addr replace 172.16.20.1/24 dev eth1
ip addr replace 198.18.35.2/30 dev eth2
ip link set dev eth2 up
sh /etc/gwos/routes.sh
ip link del gre71 2>/dev/null; ip tunnel add gre71 mode gre local 198.18.35.2 remote 198.18.1.2 ttl 64
ip link set dev gre71 mtu 1476 up
ip addr replace 10.100.0.143/31 dev gre71
ip link del gre72 2>/dev/null; ip tunnel add gre72 mode gre local 198.18.35.2 remote 198.18.2.2 ttl 64
ip link set dev gre72 mtu 1476 up
ip addr replace 10.100.0.145/31 dev gre72
ip link del gre155 2>/dev/null; ip tunnel add gre155 mode gre local 198.18.35.2 remote 198.18.3.2 ttl 64
ip link set dev gre155 mtu 1476 up
ip addr replace 10.100.1.55/31 dev gre155
ip link del gre156 2>/dev/null; ip tunnel add gre156 mode gre local 198.18.35.2 remote 198.18.4.2 ttl 64
ip link set dev gre156 mtu 1476 up
ip addr replace 10.100.1.57/31 dev gre156
ip link del gre239 2>/dev/null; ip tunnel add gre239 mode gre local 198.18.35.2 remote 198.18.5.2 ttl 64
ip link set dev gre239 mtu 1476 up
ip addr replace 10.100.1.223/31 dev gre239
ip link del gre240 2>/dev/null; ip tunnel add gre240 mode gre local 198.18.35.2 remote 198.18.6.2 ttl 64
ip link set dev gre240 mtu 1476 up
ip addr replace 10.100.1.225/31 dev gre240
echo standalone > /run/gwos/ha_state
sh /etc/gwos/ha-apply.sh
pkill -x softflowd; sleep 0.2
softflowd -i 1:eth1 -n 192.168.250.1:2055 -v 5 -s 100 -t maxlife=15 -t expint=5 -t tcp=10 -t udp=10 -t icmp=10 -t general=10 -t tcp.fin=5 -t tcp.rst=5 -p /run/softflowd.eth1.pid -c /run/softflowd.eth1.ctl inbound
softflowd -i 2:eth2 -n 192.168.250.1:2055 -v 5 -s 100 -t maxlife=15 -t expint=5 -t tcp=10 -t udp=10 -t icmp=10 -t general=10 -t tcp.fin=5 -t tcp.rst=5 -p /run/softflowd.eth2.pid -c /run/softflowd.eth2.ctl inbound
true
