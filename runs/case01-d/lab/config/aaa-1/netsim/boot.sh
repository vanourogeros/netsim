#!/bin/sh
# boot script for aaa-1 (generated)
mkdir -p /run/netsim
for i in eth1 eth2; do
  n=0; while [ ! -e /sys/class/net/$i ] && [ $n -lt 300 ]; do sleep 0.2; n=$((n+1)); done
  ethtool -K $i tso off gso off gro off >/dev/null 2>&1
  ip link set dev $i mtu 1500
  tc qdisc replace dev $i root netem delay 1ms rate 100mbit limit 200
done
sysctl -qw net.ipv4.ip_forward=1 net.ipv4.conf.all.rp_filter=0 net.ipv4.conf.default.rp_filter=0
ip addr replace 10.255.0.3/32 dev lo
ip addr replace 172.16.2.2/24 dev eth1
ip addr replace 198.18.3.2/30 dev eth2
ip link set dev eth2 up
ip rule del from 198.18.3.2 2>/dev/null; ip rule add from 198.18.3.2 table 101
ip route replace default via 198.18.3.1 dev eth2 table 101 2>/dev/null || true
ip route replace unreachable default metric 4000 table 101
ip route replace default via 198.18.3.1 dev eth2 2>/dev/null || true
ip link del gre1 2>/dev/null; ip tunnel add gre1 mode gre local 198.18.3.2 remote 198.18.1.2 ttl 64
ip link set dev gre1 mtu 1476 up
ip addr replace 10.100.0.3/31 dev gre1
ip link del gre3 2>/dev/null; ip tunnel add gre3 mode gre local 198.18.3.2 remote 198.18.2.2 ttl 64
ip link set dev gre3 mtu 1476 up
ip addr replace 10.100.0.7/31 dev gre3
ip link del gre11 2>/dev/null; ip tunnel add gre11 mode gre local 198.18.3.2 remote 198.18.5.2 ttl 64
ip link set dev gre11 mtu 1476 up
ip addr replace 10.100.0.22/31 dev gre11
ip link del gre12 2>/dev/null; ip tunnel add gre12 mode gre local 198.18.3.2 remote 198.18.6.2 ttl 64
ip link set dev gre12 mtu 1476 up
ip addr replace 10.100.0.24/31 dev gre12
pkill -x keepalived; sleep 0.2
echo backup > /run/netsim/ha_state
sh /etc/netsim/ha-apply.sh
keepalived -f /etc/netsim/keepalived.conf -p /run/netsim/keepalived.pid -r /run/netsim/vrrp.pid --log-facility=3
pkill -x softflowd; sleep 0.2
softflowd -i 1:eth1 -n 192.168.250.1:2055 -v 5 -s 100 -t maxlife=15 -t expint=5 -t tcp=10 -t udp=10 -t icmp=10 -t general=10 -t tcp.fin=5 -t tcp.rst=5 -p /run/softflowd.eth1.pid -c /run/softflowd.eth1.ctl inbound
softflowd -i 2:eth2 -n 192.168.250.1:2055 -v 5 -s 100 -t maxlife=15 -t expint=5 -t tcp=10 -t udp=10 -t icmp=10 -t general=10 -t tcp.fin=5 -t tcp.rst=5 -p /run/softflowd.eth2.pid -c /run/softflowd.eth2.ctl inbound
true
ip link set dev gre1 mtu 1400 # local change 0
ip link set dev gre3 mtu 1400 # local change 1
ip link set dev gre11 mtu 1400 # local change 2
ip link set dev gre12 mtu 1400 # local change 3
