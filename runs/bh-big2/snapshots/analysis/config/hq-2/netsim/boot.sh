#!/bin/sh
# boot script for hq-2 (generated)
mkdir -p /run/gwos
for i in eth1 eth2; do
  n=0; while [ ! -e /sys/class/net/$i ] && [ $n -lt 300 ]; do sleep 0.2; n=$((n+1)); done
  ethtool -K $i tso off gso off gro off >/dev/null 2>&1
  ip link set dev $i mtu 1500
  tc qdisc replace dev $i root netem delay 1ms rate 100mbit limit 200
done
sysctl -qw net.ipv4.igmp_max_memberships=1024 net.ipv4.ip_forward=1 net.ipv4.conf.all.rp_filter=0 net.ipv4.conf.default.rp_filter=0
ip addr replace 10.255.0.2/32 dev lo
ip addr replace 172.16.1.3/24 dev eth1
ip addr replace 198.18.2.2/30 dev eth2
ip link set dev eth2 up
sh /etc/gwos/routes.sh
ip link del gre3 2>/dev/null; ip tunnel add gre3 mode gre local 198.18.2.2 remote 198.18.3.2 ttl 64
ip link set dev gre3 mtu 1476 up
ip addr replace 10.100.0.6/31 dev gre3
ip link del gre4 2>/dev/null; ip tunnel add gre4 mode gre local 198.18.2.2 remote 198.18.4.2 ttl 64
ip link set dev gre4 mtu 1476 up
ip addr replace 10.100.0.8/31 dev gre4
ip link del gre7 2>/dev/null; ip tunnel add gre7 mode gre local 198.18.2.2 remote 198.18.5.2 ttl 64
ip link set dev gre7 mtu 1476 up
ip addr replace 10.100.0.14/31 dev gre7
ip link del gre8 2>/dev/null; ip tunnel add gre8 mode gre local 198.18.2.2 remote 198.18.6.2 ttl 64
ip link set dev gre8 mtu 1476 up
ip addr replace 10.100.0.16/31 dev gre8
ip link del gre10 2>/dev/null; ip tunnel add gre10 mode gre local 198.18.2.2 remote 198.18.7.2 ttl 64
ip link set dev gre10 mtu 1476 up
ip addr replace 10.100.0.20/31 dev gre10
ip link del gre16 2>/dev/null; ip tunnel add gre16 mode gre local 198.18.2.2 remote 198.18.7.6 ttl 64
ip link set dev gre16 mtu 1476 up
ip addr replace 10.100.0.32/31 dev gre16
ip link del gre19 2>/dev/null; ip tunnel add gre19 mode gre local 198.18.2.2 remote 198.18.8.2 ttl 64
ip link set dev gre19 mtu 1476 up
ip addr replace 10.100.0.38/31 dev gre19
ip link del gre20 2>/dev/null; ip tunnel add gre20 mode gre local 198.18.2.2 remote 198.18.9.2 ttl 64
ip link set dev gre20 mtu 1476 up
ip addr replace 10.100.0.40/31 dev gre20
ip link del gre23 2>/dev/null; ip tunnel add gre23 mode gre local 198.18.2.2 remote 198.18.10.2 ttl 64
ip link set dev gre23 mtu 1476 up
ip addr replace 10.100.0.46/31 dev gre23
ip link del gre24 2>/dev/null; ip tunnel add gre24 mode gre local 198.18.2.2 remote 198.18.11.2 ttl 64
ip link set dev gre24 mtu 1476 up
ip addr replace 10.100.0.48/31 dev gre24
ip link del gre27 2>/dev/null; ip tunnel add gre27 mode gre local 198.18.2.2 remote 198.18.12.2 ttl 64
ip link set dev gre27 mtu 1476 up
ip addr replace 10.100.0.54/31 dev gre27
ip link del gre28 2>/dev/null; ip tunnel add gre28 mode gre local 198.18.2.2 remote 198.18.13.2 ttl 64
ip link set dev gre28 mtu 1476 up
ip addr replace 10.100.0.56/31 dev gre28
ip link del gre30 2>/dev/null; ip tunnel add gre30 mode gre local 198.18.2.2 remote 198.18.14.2 ttl 64
ip link set dev gre30 mtu 1476 up
ip addr replace 10.100.0.60/31 dev gre30
ip link del gre33 2>/dev/null; ip tunnel add gre33 mode gre local 198.18.2.2 remote 198.18.15.2 ttl 64
ip link set dev gre33 mtu 1476 up
ip addr replace 10.100.0.66/31 dev gre33
ip link del gre34 2>/dev/null; ip tunnel add gre34 mode gre local 198.18.2.2 remote 198.18.16.2 ttl 64
ip link set dev gre34 mtu 1476 up
ip addr replace 10.100.0.68/31 dev gre34
ip link del gre37 2>/dev/null; ip tunnel add gre37 mode gre local 198.18.2.2 remote 198.18.17.2 ttl 64
ip link set dev gre37 mtu 1476 up
ip addr replace 10.100.0.74/31 dev gre37
ip link del gre38 2>/dev/null; ip tunnel add gre38 mode gre local 198.18.2.2 remote 198.18.18.2 ttl 64
ip link set dev gre38 mtu 1476 up
ip addr replace 10.100.0.76/31 dev gre38
ip link del gre41 2>/dev/null; ip tunnel add gre41 mode gre local 198.18.2.2 remote 198.18.19.2 ttl 64
ip link set dev gre41 mtu 1476 up
ip addr replace 10.100.0.82/31 dev gre41
ip link del gre42 2>/dev/null; ip tunnel add gre42 mode gre local 198.18.2.2 remote 198.18.20.2 ttl 64
ip link set dev gre42 mtu 1476 up
ip addr replace 10.100.0.84/31 dev gre42
ip link del gre44 2>/dev/null; ip tunnel add gre44 mode gre local 198.18.2.2 remote 198.18.21.2 ttl 64
ip link set dev gre44 mtu 1476 up
ip addr replace 10.100.0.88/31 dev gre44
ip link del gre47 2>/dev/null; ip tunnel add gre47 mode gre local 198.18.2.2 remote 198.18.22.2 ttl 64
ip link set dev gre47 mtu 1476 up
ip addr replace 10.100.0.94/31 dev gre47
ip link del gre48 2>/dev/null; ip tunnel add gre48 mode gre local 198.18.2.2 remote 198.18.23.2 ttl 64
ip link set dev gre48 mtu 1476 up
ip addr replace 10.100.0.96/31 dev gre48
ip link del gre51 2>/dev/null; ip tunnel add gre51 mode gre local 198.18.2.2 remote 198.18.24.2 ttl 64
ip link set dev gre51 mtu 1476 up
ip addr replace 10.100.0.102/31 dev gre51
ip link del gre52 2>/dev/null; ip tunnel add gre52 mode gre local 198.18.2.2 remote 198.18.25.2 ttl 64
ip link set dev gre52 mtu 1476 up
ip addr replace 10.100.0.104/31 dev gre52
ip link del gre55 2>/dev/null; ip tunnel add gre55 mode gre local 198.18.2.2 remote 198.18.26.2 ttl 64
ip link set dev gre55 mtu 1476 up
ip addr replace 10.100.0.110/31 dev gre55
ip link del gre56 2>/dev/null; ip tunnel add gre56 mode gre local 198.18.2.2 remote 198.18.27.2 ttl 64
ip link set dev gre56 mtu 1476 up
ip addr replace 10.100.0.112/31 dev gre56
ip link del gre58 2>/dev/null; ip tunnel add gre58 mode gre local 198.18.2.2 remote 198.18.28.2 ttl 64
ip link set dev gre58 mtu 1476 up
ip addr replace 10.100.0.116/31 dev gre58
ip link del gre61 2>/dev/null; ip tunnel add gre61 mode gre local 198.18.2.2 remote 198.18.29.2 ttl 64
ip link set dev gre61 mtu 1476 up
ip addr replace 10.100.0.122/31 dev gre61
ip link del gre62 2>/dev/null; ip tunnel add gre62 mode gre local 198.18.2.2 remote 198.18.30.2 ttl 64
ip link set dev gre62 mtu 1476 up
ip addr replace 10.100.0.124/31 dev gre62
ip link del gre65 2>/dev/null; ip tunnel add gre65 mode gre local 198.18.2.2 remote 198.18.31.2 ttl 64
ip link set dev gre65 mtu 1476 up
ip addr replace 10.100.0.130/31 dev gre65
ip link del gre66 2>/dev/null; ip tunnel add gre66 mode gre local 198.18.2.2 remote 198.18.32.2 ttl 64
ip link set dev gre66 mtu 1476 up
ip addr replace 10.100.0.132/31 dev gre66
ip link del gre69 2>/dev/null; ip tunnel add gre69 mode gre local 198.18.2.2 remote 198.18.33.2 ttl 64
ip link set dev gre69 mtu 1476 up
ip addr replace 10.100.0.138/31 dev gre69
ip link del gre70 2>/dev/null; ip tunnel add gre70 mode gre local 198.18.2.2 remote 198.18.34.2 ttl 64
ip link set dev gre70 mtu 1476 up
ip addr replace 10.100.0.140/31 dev gre70
ip link del gre72 2>/dev/null; ip tunnel add gre72 mode gre local 198.18.2.2 remote 198.18.35.2 ttl 64
ip link set dev gre72 mtu 1476 up
ip addr replace 10.100.0.144/31 dev gre72
ip link del gre75 2>/dev/null; ip tunnel add gre75 mode gre local 198.18.2.2 remote 198.18.36.2 ttl 64
ip link set dev gre75 mtu 1476 up
ip addr replace 10.100.0.150/31 dev gre75
ip link del gre76 2>/dev/null; ip tunnel add gre76 mode gre local 198.18.2.2 remote 198.18.37.2 ttl 64
ip link set dev gre76 mtu 1476 up
ip addr replace 10.100.0.152/31 dev gre76
ip link del gre79 2>/dev/null; ip tunnel add gre79 mode gre local 198.18.2.2 remote 198.18.38.2 ttl 64
ip link set dev gre79 mtu 1476 up
ip addr replace 10.100.0.158/31 dev gre79
ip link del gre80 2>/dev/null; ip tunnel add gre80 mode gre local 198.18.2.2 remote 198.18.39.2 ttl 64
ip link set dev gre80 mtu 1476 up
ip addr replace 10.100.0.160/31 dev gre80
ip link del gre83 2>/dev/null; ip tunnel add gre83 mode gre local 198.18.2.2 remote 198.18.40.2 ttl 64
ip link set dev gre83 mtu 1476 up
ip addr replace 10.100.0.166/31 dev gre83
ip link del gre84 2>/dev/null; ip tunnel add gre84 mode gre local 198.18.2.2 remote 198.18.41.2 ttl 64
ip link set dev gre84 mtu 1476 up
ip addr replace 10.100.0.168/31 dev gre84
ip link del gre86 2>/dev/null; ip tunnel add gre86 mode gre local 198.18.2.2 remote 198.18.42.2 ttl 64
ip link set dev gre86 mtu 1476 up
ip addr replace 10.100.0.172/31 dev gre86
ip link del gre89 2>/dev/null; ip tunnel add gre89 mode gre local 198.18.2.2 remote 198.18.43.2 ttl 64
ip link set dev gre89 mtu 1476 up
ip addr replace 10.100.0.178/31 dev gre89
ip link del gre90 2>/dev/null; ip tunnel add gre90 mode gre local 198.18.2.2 remote 198.18.44.2 ttl 64
ip link set dev gre90 mtu 1476 up
ip addr replace 10.100.0.180/31 dev gre90
ip link del gre93 2>/dev/null; ip tunnel add gre93 mode gre local 198.18.2.2 remote 198.18.45.2 ttl 64
ip link set dev gre93 mtu 1476 up
ip addr replace 10.100.0.186/31 dev gre93
ip link del gre94 2>/dev/null; ip tunnel add gre94 mode gre local 198.18.2.2 remote 198.18.46.2 ttl 64
ip link set dev gre94 mtu 1476 up
ip addr replace 10.100.0.188/31 dev gre94
ip link del gre97 2>/dev/null; ip tunnel add gre97 mode gre local 198.18.2.2 remote 198.18.47.2 ttl 64
ip link set dev gre97 mtu 1476 up
ip addr replace 10.100.0.194/31 dev gre97
ip link del gre98 2>/dev/null; ip tunnel add gre98 mode gre local 198.18.2.2 remote 198.18.48.2 ttl 64
ip link set dev gre98 mtu 1476 up
ip addr replace 10.100.0.196/31 dev gre98
ip link del gre100 2>/dev/null; ip tunnel add gre100 mode gre local 198.18.2.2 remote 198.18.49.2 ttl 64
ip link set dev gre100 mtu 1476 up
ip addr replace 10.100.0.200/31 dev gre100
pkill -x keepalived; sleep 0.2
echo backup > /run/gwos/ha_state
sh /etc/gwos/ha-apply.sh
keepalived -f /etc/gwos/keepalived.conf -p /run/gwos/keepalived.pid -r /run/gwos/vrrp.pid --log-facility=3
pkill -x softflowd; sleep 0.2
softflowd -i 1:eth1 -n 192.168.250.1:2055 -v 5 -s 100 -t maxlife=15 -t expint=5 -t tcp=10 -t udp=10 -t icmp=10 -t general=10 -t tcp.fin=5 -t tcp.rst=5 -p /run/softflowd.eth1.pid -c /run/softflowd.eth1.ctl inbound
softflowd -i 2:eth2 -n 192.168.250.1:2055 -v 5 -s 100 -t maxlife=15 -t expint=5 -t tcp=10 -t udp=10 -t icmp=10 -t general=10 -t tcp.fin=5 -t tcp.rst=5 -p /run/softflowd.eth2.pid -c /run/softflowd.eth2.ctl inbound
true
