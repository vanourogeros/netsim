#!/bin/sh
# boot script for bax-1 (generated)
mkdir -p /run/gwos
for i in eth1 eth2; do
  n=0; while [ ! -e /sys/class/net/$i ] && [ $n -lt 300 ]; do sleep 0.2; n=$((n+1)); done
  ethtool -K $i tso off gso off gro off >/dev/null 2>&1
  ip link set dev $i mtu 1500
  tc qdisc replace dev $i root netem delay 1ms rate 100mbit limit 200
done
sysctl -qw net.ipv4.igmp_max_memberships=1024 net.ipv4.ip_forward=1 net.ipv4.conf.all.rp_filter=0 net.ipv4.conf.default.rp_filter=0
ip addr replace 10.255.0.49/32 dev lo
ip addr replace 172.16.28.1/24 dev eth1
ip addr replace 198.18.49.2/30 dev eth2
ip link set dev eth2 up
sh /etc/gwos/routes.sh
ip link del gre99 2>/dev/null; ip tunnel add gre99 mode gre local 198.18.49.2 remote 198.18.1.2 ttl 64
ip link set dev gre99 mtu 1476 up
ip addr replace 10.100.0.199/31 dev gre99
ip link del gre100 2>/dev/null; ip tunnel add gre100 mode gre local 198.18.49.2 remote 198.18.2.2 ttl 64
ip link set dev gre100 mtu 1476 up
ip addr replace 10.100.0.201/31 dev gre100
ip link del gre183 2>/dev/null; ip tunnel add gre183 mode gre local 198.18.49.2 remote 198.18.3.2 ttl 64
ip link set dev gre183 mtu 1476 up
ip addr replace 10.100.1.111/31 dev gre183
ip link del gre184 2>/dev/null; ip tunnel add gre184 mode gre local 198.18.49.2 remote 198.18.4.2 ttl 64
ip link set dev gre184 mtu 1476 up
ip addr replace 10.100.1.113/31 dev gre184
ip link del gre267 2>/dev/null; ip tunnel add gre267 mode gre local 198.18.49.2 remote 198.18.5.2 ttl 64
ip link set dev gre267 mtu 1476 up
ip addr replace 10.100.2.23/31 dev gre267
ip link del gre268 2>/dev/null; ip tunnel add gre268 mode gre local 198.18.49.2 remote 198.18.6.2 ttl 64
ip link set dev gre268 mtu 1476 up
ip addr replace 10.100.2.25/31 dev gre268
echo standalone > /run/gwos/ha_state
sh /etc/gwos/ha-apply.sh
pkill -x softflowd; sleep 0.2
softflowd -i 1:eth1 -n 192.168.250.1:2055 -v 5 -s 100 -t maxlife=15 -t expint=5 -t tcp=10 -t udp=10 -t icmp=10 -t general=10 -t tcp.fin=5 -t tcp.rst=5 -p /run/softflowd.eth1.pid -c /run/softflowd.eth1.ctl inbound
softflowd -i 2:eth2 -n 192.168.250.1:2055 -v 5 -s 100 -t maxlife=15 -t expint=5 -t tcp=10 -t udp=10 -t icmp=10 -t general=10 -t tcp.fin=5 -t tcp.rst=5 -p /run/softflowd.eth2.pid -c /run/softflowd.eth2.ctl inbound
true
