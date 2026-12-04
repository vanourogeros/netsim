#!/bin/sh
# boot script for bau-1 (generated)
mkdir -p /run/gwos
for i in eth1 eth2; do
  n=0; while [ ! -e /sys/class/net/$i ] && [ $n -lt 300 ]; do sleep 0.2; n=$((n+1)); done
  ethtool -K $i tso off gso off gro off >/dev/null 2>&1
  ip link set dev $i mtu 1500
  tc qdisc replace dev $i root netem delay 1ms rate 100mbit limit 200
done
sysctl -qw net.ipv4.igmp_max_memberships=1024 net.ipv4.ip_forward=1 net.ipv4.conf.all.rp_filter=0 net.ipv4.conf.default.rp_filter=0
ip addr replace 10.255.0.43/32 dev lo
ip addr replace 172.16.25.2/24 dev eth1
ip addr replace 198.18.43.2/30 dev eth2
ip link set dev eth2 up
sh /etc/gwos/routes.sh
ip link del gre87 2>/dev/null; ip tunnel add gre87 mode gre local 198.18.43.2 remote 198.18.1.2 ttl 64
ip link set dev gre87 mtu 1476 up
ip addr replace 10.100.0.175/31 dev gre87
ip link del gre89 2>/dev/null; ip tunnel add gre89 mode gre local 198.18.43.2 remote 198.18.2.2 ttl 64
ip link set dev gre89 mtu 1476 up
ip addr replace 10.100.0.179/31 dev gre89
ip link del gre171 2>/dev/null; ip tunnel add gre171 mode gre local 198.18.43.2 remote 198.18.3.2 ttl 64
ip link set dev gre171 mtu 1476 up
ip addr replace 10.100.1.87/31 dev gre171
ip link del gre173 2>/dev/null; ip tunnel add gre173 mode gre local 198.18.43.2 remote 198.18.4.2 ttl 64
ip link set dev gre173 mtu 1476 up
ip addr replace 10.100.1.91/31 dev gre173
ip link del gre255 2>/dev/null; ip tunnel add gre255 mode gre local 198.18.43.2 remote 198.18.5.2 ttl 64
ip link set dev gre255 mtu 1476 up
ip addr replace 10.100.1.255/31 dev gre255
ip link del gre257 2>/dev/null; ip tunnel add gre257 mode gre local 198.18.43.2 remote 198.18.6.2 ttl 64
ip link set dev gre257 mtu 1476 up
ip addr replace 10.100.2.3/31 dev gre257
pkill -x keepalived; sleep 0.2
echo backup > /run/gwos/ha_state
sh /etc/gwos/ha-apply.sh
keepalived -f /etc/gwos/keepalived.conf -p /run/gwos/keepalived.pid -r /run/gwos/vrrp.pid --log-facility=3
pkill -x softflowd; sleep 0.2
softflowd -i 1:eth1 -n 192.168.250.1:2055 -v 5 -s 100 -t maxlife=15 -t expint=5 -t tcp=10 -t udp=10 -t icmp=10 -t general=10 -t tcp.fin=5 -t tcp.rst=5 -p /run/softflowd.eth1.pid -c /run/softflowd.eth1.ctl inbound
softflowd -i 2:eth2 -n 192.168.250.1:2055 -v 5 -s 100 -t maxlife=15 -t expint=5 -t tcp=10 -t udp=10 -t icmp=10 -t general=10 -t tcp.fin=5 -t tcp.rst=5 -p /run/softflowd.eth2.pid -c /run/softflowd.eth2.ctl inbound
true
