#!/bin/sh
# boot script for bal-1 (generated)
mkdir -p /run/gwos
for i in eth1 eth2; do
  n=0; while [ ! -e /sys/class/net/$i ] && [ $n -lt 300 ]; do sleep 0.2; n=$((n+1)); done
  ethtool -K $i tso off gso off gro off >/dev/null 2>&1
  ip link set dev $i mtu 1500
  tc qdisc replace dev $i root netem delay 1ms rate 100mbit limit 200
done
sysctl -qw net.ipv4.igmp_max_memberships=1024 net.ipv4.ip_forward=1 net.ipv4.conf.all.rp_filter=0 net.ipv4.conf.default.rp_filter=0
ip addr replace 10.255.0.28/32 dev lo
ip addr replace 172.16.16.1/24 dev eth1
ip addr replace 198.18.28.2/30 dev eth2
ip link set dev eth2 up
sh /etc/gwos/routes.sh
ip link del gre57 2>/dev/null; ip tunnel add gre57 mode gre local 198.18.28.2 remote 198.18.1.2 ttl 64
ip link set dev gre57 mtu 1476 up
ip addr replace 10.100.0.115/31 dev gre57
ip link del gre58 2>/dev/null; ip tunnel add gre58 mode gre local 198.18.28.2 remote 198.18.2.2 ttl 64
ip link set dev gre58 mtu 1476 up
ip addr replace 10.100.0.117/31 dev gre58
ip link del gre141 2>/dev/null; ip tunnel add gre141 mode gre local 198.18.28.2 remote 198.18.3.2 ttl 64
ip link set dev gre141 mtu 1476 up
ip addr replace 10.100.1.27/31 dev gre141
ip link del gre142 2>/dev/null; ip tunnel add gre142 mode gre local 198.18.28.2 remote 198.18.4.2 ttl 64
ip link set dev gre142 mtu 1476 up
ip addr replace 10.100.1.29/31 dev gre142
ip link del gre225 2>/dev/null; ip tunnel add gre225 mode gre local 198.18.28.2 remote 198.18.5.2 ttl 64
ip link set dev gre225 mtu 1476 up
ip addr replace 10.100.1.195/31 dev gre225
ip link del gre226 2>/dev/null; ip tunnel add gre226 mode gre local 198.18.28.2 remote 198.18.6.2 ttl 64
ip link set dev gre226 mtu 1476 up
ip addr replace 10.100.1.197/31 dev gre226
echo standalone > /run/gwos/ha_state
sh /etc/gwos/ha-apply.sh
pkill -x softflowd; sleep 0.2
softflowd -i 1:eth1 -n 192.168.250.1:2055 -v 5 -s 100 -t maxlife=15 -t expint=5 -t tcp=10 -t udp=10 -t icmp=10 -t general=10 -t tcp.fin=5 -t tcp.rst=5 -p /run/softflowd.eth1.pid -c /run/softflowd.eth1.ctl inbound
softflowd -i 2:eth2 -n 192.168.250.1:2055 -v 5 -s 100 -t maxlife=15 -t expint=5 -t tcp=10 -t udp=10 -t icmp=10 -t general=10 -t tcp.fin=5 -t tcp.rst=5 -p /run/softflowd.eth2.pid -c /run/softflowd.eth2.ctl inbound
true
