#!/bin/sh
# boot script for aac-1 (generated)
mkdir -p /run/netsim
for i in eth1 eth2 eth3; do
  n=0; while [ ! -e /sys/class/net/$i ] && [ $n -lt 300 ]; do sleep 0.2; n=$((n+1)); done
  ethtool -K $i tso off gso off gro off >/dev/null 2>&1
  ip link set dev $i mtu 1500
  tc qdisc replace dev $i root netem delay 1ms rate 100mbit limit 200
done
sysctl -qw net.ipv4.ip_forward=1 net.ipv4.conf.all.rp_filter=0 net.ipv4.conf.default.rp_filter=0
ip addr replace 10.255.0.7/32 dev lo
ip addr replace 172.16.4.1/24 dev eth1
ip addr replace 198.18.7.2/30 dev eth2
ip link set dev eth2 up
ip rule del from 198.18.7.2 2>/dev/null; ip rule add from 198.18.7.2 table 101
ip route replace default via 198.18.7.1 dev eth2 table 101 2>/dev/null || true
ip route replace unreachable default metric 4000 table 101
ip addr replace 198.18.7.6/30 dev eth3
ip link set dev eth3 down
ip rule del from 198.18.7.6 2>/dev/null; ip rule add from 198.18.7.6 table 102
ip route replace default via 198.18.7.5 dev eth3 table 102 2>/dev/null || true
ip route replace unreachable default metric 4000 table 102
ip route replace default via 198.18.7.1 dev eth2 2>/dev/null || true
ip link del gre9 2>/dev/null; ip tunnel add gre9 mode gre local 198.18.7.2 remote 198.18.1.2 ttl 64
ip link set dev gre9 mtu 1476 up
ip addr replace 10.100.0.19/31 dev gre9
ip link del gre10 2>/dev/null; ip tunnel add gre10 mode gre local 198.18.7.2 remote 198.18.2.2 ttl 64
ip link set dev gre10 mtu 1476 up
ip addr replace 10.100.0.21/31 dev gre10
ip link del gre15 2>/dev/null; ip tunnel add gre15 mode gre local 198.18.7.6 remote 198.18.1.2 ttl 64
ip link set dev gre15 mtu 1476 up
ip addr replace 10.100.0.31/31 dev gre15
ip link del gre16 2>/dev/null; ip tunnel add gre16 mode gre local 198.18.7.6 remote 198.18.2.2 ttl 64
ip link set dev gre16 mtu 1476 up
ip addr replace 10.100.0.33/31 dev gre16
echo standalone > /run/netsim/ha_state
sh /etc/netsim/ha-apply.sh
pkill -x softflowd; sleep 0.2
softflowd -i 1:eth1 -n 192.168.250.1:2055 -v 5 -s 100 -t maxlife=15 -t expint=5 -t tcp=10 -t udp=10 -t icmp=10 -t general=10 -t tcp.fin=5 -t tcp.rst=5 -p /run/softflowd.eth1.pid -c /run/softflowd.eth1.ctl inbound
softflowd -i 2:eth2 -n 192.168.250.1:2055 -v 5 -s 100 -t maxlife=15 -t expint=5 -t tcp=10 -t udp=10 -t icmp=10 -t general=10 -t tcp.fin=5 -t tcp.rst=5 -p /run/softflowd.eth2.pid -c /run/softflowd.eth2.ctl inbound
softflowd -i 3:eth3 -n 192.168.250.1:2055 -v 5 -s 100 -t maxlife=15 -t expint=5 -t tcp=10 -t udp=10 -t icmp=10 -t general=10 -t tcp.fin=5 -t tcp.rst=5 -p /run/softflowd.eth3.pid -c /run/softflowd.eth3.ctl inbound
true
