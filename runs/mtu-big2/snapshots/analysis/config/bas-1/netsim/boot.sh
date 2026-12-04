#!/bin/sh
# boot script for bas-1 (generated)
mkdir -p /run/gwos
for i in eth1 eth2; do
  n=0; while [ ! -e /sys/class/net/$i ] && [ $n -lt 300 ]; do sleep 0.2; n=$((n+1)); done
  ethtool -K $i tso off gso off gro off >/dev/null 2>&1
  ip link set dev $i mtu 1500
  tc qdisc replace dev $i root netem delay 1ms rate 100mbit limit 200
done
sysctl -qw net.ipv4.igmp_max_memberships=1024 net.ipv4.ip_forward=1 net.ipv4.conf.all.rp_filter=0 net.ipv4.conf.default.rp_filter=0
ip addr replace 10.255.0.40/32 dev lo
ip addr replace 172.16.23.2/24 dev eth1
ip addr replace 198.18.40.2/30 dev eth2
ip link set dev eth2 up
sh /etc/gwos/routes.sh
ip link del gre81 2>/dev/null; ip tunnel add gre81 mode gre local 198.18.40.2 remote 198.18.1.2 ttl 64
ip link set dev gre81 mtu 1476 up
ip addr replace 10.100.0.163/31 dev gre81
ip link del gre83 2>/dev/null; ip tunnel add gre83 mode gre local 198.18.40.2 remote 198.18.2.2 ttl 64
ip link set dev gre83 mtu 1476 up
ip addr replace 10.100.0.167/31 dev gre83
ip link del gre165 2>/dev/null; ip tunnel add gre165 mode gre local 198.18.40.2 remote 198.18.3.2 ttl 64
ip link set dev gre165 mtu 1476 up
ip addr replace 10.100.1.75/31 dev gre165
ip link del gre167 2>/dev/null; ip tunnel add gre167 mode gre local 198.18.40.2 remote 198.18.4.2 ttl 64
ip link set dev gre167 mtu 1476 up
ip addr replace 10.100.1.79/31 dev gre167
ip link del gre249 2>/dev/null; ip tunnel add gre249 mode gre local 198.18.40.2 remote 198.18.5.2 ttl 64
ip link set dev gre249 mtu 1476 up
ip addr replace 10.100.1.243/31 dev gre249
ip link del gre251 2>/dev/null; ip tunnel add gre251 mode gre local 198.18.40.2 remote 198.18.6.2 ttl 64
ip link set dev gre251 mtu 1476 up
ip addr replace 10.100.1.247/31 dev gre251
pkill -x keepalived; sleep 0.2
echo backup > /run/gwos/ha_state
sh /etc/gwos/ha-apply.sh
keepalived -f /etc/gwos/keepalived.conf -p /run/gwos/keepalived.pid -r /run/gwos/vrrp.pid --log-facility=3
pkill -x softflowd; sleep 0.2
softflowd -i 1:eth1 -n 192.168.250.1:2055 -v 5 -s 100 -t maxlife=15 -t expint=5 -t tcp=10 -t udp=10 -t icmp=10 -t general=10 -t tcp.fin=5 -t tcp.rst=5 -p /run/softflowd.eth1.pid -c /run/softflowd.eth1.ctl inbound
softflowd -i 2:eth2 -n 192.168.250.1:2055 -v 5 -s 100 -t maxlife=15 -t expint=5 -t tcp=10 -t udp=10 -t icmp=10 -t general=10 -t tcp.fin=5 -t tcp.rst=5 -p /run/softflowd.eth2.pid -c /run/softflowd.eth2.ctl inbound
true
