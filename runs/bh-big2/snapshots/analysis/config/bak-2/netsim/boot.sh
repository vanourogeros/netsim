#!/bin/sh
# boot script for bak-2 (generated)
mkdir -p /run/gwos
for i in eth1 eth2; do
  n=0; while [ ! -e /sys/class/net/$i ] && [ $n -lt 300 ]; do sleep 0.2; n=$((n+1)); done
  ethtool -K $i tso off gso off gro off >/dev/null 2>&1
  ip link set dev $i mtu 1500
  tc qdisc replace dev $i root netem delay 1ms rate 100mbit limit 200
done
sysctl -qw net.ipv4.igmp_max_memberships=1024 net.ipv4.ip_forward=1 net.ipv4.conf.all.rp_filter=0 net.ipv4.conf.default.rp_filter=0
ip addr replace 10.255.0.27/32 dev lo
ip addr replace 172.16.15.3/24 dev eth1
ip addr replace 198.18.27.2/30 dev eth2
ip link set dev eth2 up
sh /etc/gwos/routes.sh
ip link del gre54 2>/dev/null; ip tunnel add gre54 mode gre local 198.18.27.2 remote 198.18.1.2 ttl 64
ip link set dev gre54 mtu 1476 up
ip addr replace 10.100.0.109/31 dev gre54
ip link del gre56 2>/dev/null; ip tunnel add gre56 mode gre local 198.18.27.2 remote 198.18.2.2 ttl 64
ip link set dev gre56 mtu 1476 up
ip addr replace 10.100.0.113/31 dev gre56
ip link del gre138 2>/dev/null; ip tunnel add gre138 mode gre local 198.18.27.2 remote 198.18.3.2 ttl 64
ip link set dev gre138 mtu 1476 up
ip addr replace 10.100.1.21/31 dev gre138
ip link del gre140 2>/dev/null; ip tunnel add gre140 mode gre local 198.18.27.2 remote 198.18.4.2 ttl 64
ip link set dev gre140 mtu 1476 up
ip addr replace 10.100.1.25/31 dev gre140
ip link del gre222 2>/dev/null; ip tunnel add gre222 mode gre local 198.18.27.2 remote 198.18.5.2 ttl 64
ip link set dev gre222 mtu 1476 up
ip addr replace 10.100.1.189/31 dev gre222
ip link del gre224 2>/dev/null; ip tunnel add gre224 mode gre local 198.18.27.2 remote 198.18.6.2 ttl 64
ip link set dev gre224 mtu 1476 up
ip addr replace 10.100.1.193/31 dev gre224
pkill -x keepalived; sleep 0.2
echo backup > /run/gwos/ha_state
sh /etc/gwos/ha-apply.sh
keepalived -f /etc/gwos/keepalived.conf -p /run/gwos/keepalived.pid -r /run/gwos/vrrp.pid --log-facility=3
pkill -x softflowd; sleep 0.2
softflowd -i 1:eth1 -n 192.168.250.1:2055 -v 5 -s 100 -t maxlife=15 -t expint=5 -t tcp=10 -t udp=10 -t icmp=10 -t general=10 -t tcp.fin=5 -t tcp.rst=5 -p /run/softflowd.eth1.pid -c /run/softflowd.eth1.ctl inbound
softflowd -i 2:eth2 -n 192.168.250.1:2055 -v 5 -s 100 -t maxlife=15 -t expint=5 -t tcp=10 -t udp=10 -t icmp=10 -t general=10 -t tcp.fin=5 -t tcp.rst=5 -p /run/softflowd.eth2.pid -c /run/softflowd.eth2.ctl inbound
true
