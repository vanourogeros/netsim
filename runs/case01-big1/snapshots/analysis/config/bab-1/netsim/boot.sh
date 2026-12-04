#!/bin/sh
# boot script for bab-1 (generated)
mkdir -p /run/gwos
for i in eth1 eth2; do
  n=0; while [ ! -e /sys/class/net/$i ] && [ $n -lt 300 ]; do sleep 0.2; n=$((n+1)); done
  ethtool -K $i tso off gso off gro off >/dev/null 2>&1
  ip link set dev $i mtu 1500
  tc qdisc replace dev $i root netem delay 1ms rate 100mbit limit 200
done
sysctl -qw net.ipv4.igmp_max_memberships=1024 net.ipv4.ip_forward=1 net.ipv4.conf.all.rp_filter=0 net.ipv4.conf.default.rp_filter=0
ip addr replace 10.255.0.10/32 dev lo
ip addr replace 172.16.6.2/24 dev eth1
ip addr replace 198.18.10.2/30 dev eth2
ip link set dev eth2 up
sh /etc/gwos/routes.sh
ip link del gre21 2>/dev/null; ip tunnel add gre21 mode gre local 198.18.10.2 remote 198.18.1.2 ttl 64
ip link set dev gre21 mtu 1476 up
ip addr replace 10.100.0.43/31 dev gre21
ip link del gre23 2>/dev/null; ip tunnel add gre23 mode gre local 198.18.10.2 remote 198.18.2.2 ttl 64
ip link set dev gre23 mtu 1476 up
ip addr replace 10.100.0.47/31 dev gre23
ip link del gre105 2>/dev/null; ip tunnel add gre105 mode gre local 198.18.10.2 remote 198.18.3.2 ttl 64
ip link set dev gre105 mtu 1476 up
ip addr replace 10.100.0.211/31 dev gre105
ip link del gre107 2>/dev/null; ip tunnel add gre107 mode gre local 198.18.10.2 remote 198.18.4.2 ttl 64
ip link set dev gre107 mtu 1476 up
ip addr replace 10.100.0.215/31 dev gre107
ip link del gre189 2>/dev/null; ip tunnel add gre189 mode gre local 198.18.10.2 remote 198.18.5.2 ttl 64
ip link set dev gre189 mtu 1476 up
ip addr replace 10.100.1.123/31 dev gre189
ip link del gre191 2>/dev/null; ip tunnel add gre191 mode gre local 198.18.10.2 remote 198.18.6.2 ttl 64
ip link set dev gre191 mtu 1476 up
ip addr replace 10.100.1.127/31 dev gre191
pkill -x keepalived; sleep 0.2
echo backup > /run/gwos/ha_state
sh /etc/gwos/ha-apply.sh
keepalived -f /etc/gwos/keepalived.conf -p /run/gwos/keepalived.pid -r /run/gwos/vrrp.pid --log-facility=3
pkill -x softflowd; sleep 0.2
softflowd -i 1:eth1 -n 192.168.250.1:2055 -v 5 -s 100 -t maxlife=15 -t expint=5 -t tcp=10 -t udp=10 -t icmp=10 -t general=10 -t tcp.fin=5 -t tcp.rst=5 -p /run/softflowd.eth1.pid -c /run/softflowd.eth1.ctl inbound
softflowd -i 2:eth2 -n 192.168.250.1:2055 -v 5 -s 100 -t maxlife=15 -t expint=5 -t tcp=10 -t udp=10 -t icmp=10 -t general=10 -t tcp.fin=5 -t tcp.rst=5 -p /run/softflowd.eth2.pid -c /run/softflowd.eth2.ctl inbound
true
