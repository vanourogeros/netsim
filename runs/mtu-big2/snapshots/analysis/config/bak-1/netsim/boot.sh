#!/bin/sh
# boot script for bak-1 (generated)
mkdir -p /run/gwos
for i in eth1 eth2; do
  n=0; while [ ! -e /sys/class/net/$i ] && [ $n -lt 300 ]; do sleep 0.2; n=$((n+1)); done
  ethtool -K $i tso off gso off gro off >/dev/null 2>&1
  ip link set dev $i mtu 1500
  tc qdisc replace dev $i root netem delay 1ms rate 100mbit limit 200
done
sysctl -qw net.ipv4.igmp_max_memberships=1024 net.ipv4.ip_forward=1 net.ipv4.conf.all.rp_filter=0 net.ipv4.conf.default.rp_filter=0
ip addr replace 10.255.0.26/32 dev lo
ip addr replace 172.16.15.2/24 dev eth1
ip addr replace 198.18.26.2/30 dev eth2
ip link set dev eth2 up
sh /etc/gwos/routes.sh
ip link del gre53 2>/dev/null; ip tunnel add gre53 mode gre local 198.18.26.2 remote 198.18.1.2 ttl 64
ip link set dev gre53 mtu 1476 up
ip addr replace 10.100.0.107/31 dev gre53
ip link del gre55 2>/dev/null; ip tunnel add gre55 mode gre local 198.18.26.2 remote 198.18.2.2 ttl 64
ip link set dev gre55 mtu 1476 up
ip addr replace 10.100.0.111/31 dev gre55
ip link del gre137 2>/dev/null; ip tunnel add gre137 mode gre local 198.18.26.2 remote 198.18.3.2 ttl 64
ip link set dev gre137 mtu 1476 up
ip addr replace 10.100.1.19/31 dev gre137
ip link del gre139 2>/dev/null; ip tunnel add gre139 mode gre local 198.18.26.2 remote 198.18.4.2 ttl 64
ip link set dev gre139 mtu 1476 up
ip addr replace 10.100.1.23/31 dev gre139
ip link del gre221 2>/dev/null; ip tunnel add gre221 mode gre local 198.18.26.2 remote 198.18.5.2 ttl 64
ip link set dev gre221 mtu 1476 up
ip addr replace 10.100.1.187/31 dev gre221
ip link del gre223 2>/dev/null; ip tunnel add gre223 mode gre local 198.18.26.2 remote 198.18.6.2 ttl 64
ip link set dev gre223 mtu 1476 up
ip addr replace 10.100.1.191/31 dev gre223
pkill -x keepalived; sleep 0.2
echo backup > /run/gwos/ha_state
sh /etc/gwos/ha-apply.sh
keepalived -f /etc/gwos/keepalived.conf -p /run/gwos/keepalived.pid -r /run/gwos/vrrp.pid --log-facility=3
pkill -x softflowd; sleep 0.2
softflowd -i 1:eth1 -n 192.168.250.1:2055 -v 5 -s 100 -t maxlife=15 -t expint=5 -t tcp=10 -t udp=10 -t icmp=10 -t general=10 -t tcp.fin=5 -t tcp.rst=5 -p /run/softflowd.eth1.pid -c /run/softflowd.eth1.ctl inbound
softflowd -i 2:eth2 -n 192.168.250.1:2055 -v 5 -s 100 -t maxlife=15 -t expint=5 -t tcp=10 -t udp=10 -t icmp=10 -t general=10 -t tcp.fin=5 -t tcp.rst=5 -p /run/softflowd.eth2.pid -c /run/softflowd.eth2.ctl inbound
true
