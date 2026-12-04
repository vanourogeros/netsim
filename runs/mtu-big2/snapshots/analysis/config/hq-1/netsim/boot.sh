#!/bin/sh
# boot script for hq-1 (generated)
mkdir -p /run/gwos
for i in eth1 eth2; do
  n=0; while [ ! -e /sys/class/net/$i ] && [ $n -lt 300 ]; do sleep 0.2; n=$((n+1)); done
  ethtool -K $i tso off gso off gro off >/dev/null 2>&1
  ip link set dev $i mtu 1500
  tc qdisc replace dev $i root netem delay 1ms rate 100mbit limit 200
done
sysctl -qw net.ipv4.igmp_max_memberships=1024 net.ipv4.ip_forward=1 net.ipv4.conf.all.rp_filter=0 net.ipv4.conf.default.rp_filter=0
ip addr replace 10.255.0.1/32 dev lo
ip addr replace 172.16.1.2/24 dev eth1
ip addr replace 198.18.1.2/30 dev eth2
ip link set dev eth2 up
sh /etc/gwos/routes.sh
ip link del gre1 2>/dev/null; ip tunnel add gre1 mode gre local 198.18.1.2 remote 198.18.3.2 ttl 64
ip link set dev gre1 mtu 1476 up
ip addr replace 10.100.0.2/31 dev gre1
ip link del gre2 2>/dev/null; ip tunnel add gre2 mode gre local 198.18.1.2 remote 198.18.4.2 ttl 64
ip link set dev gre2 mtu 1476 up
ip addr replace 10.100.0.4/31 dev gre2
ip link del gre5 2>/dev/null; ip tunnel add gre5 mode gre local 198.18.1.2 remote 198.18.5.2 ttl 64
ip link set dev gre5 mtu 1476 up
ip addr replace 10.100.0.10/31 dev gre5
ip link del gre6 2>/dev/null; ip tunnel add gre6 mode gre local 198.18.1.2 remote 198.18.6.2 ttl 64
ip link set dev gre6 mtu 1476 up
ip addr replace 10.100.0.12/31 dev gre6
ip link del gre9 2>/dev/null; ip tunnel add gre9 mode gre local 198.18.1.2 remote 198.18.7.2 ttl 64
ip link set dev gre9 mtu 1476 up
ip addr replace 10.100.0.18/31 dev gre9
ip link del gre15 2>/dev/null; ip tunnel add gre15 mode gre local 198.18.1.2 remote 198.18.7.6 ttl 64
ip link set dev gre15 mtu 1476 up
ip addr replace 10.100.0.30/31 dev gre15
ip link del gre17 2>/dev/null; ip tunnel add gre17 mode gre local 198.18.1.2 remote 198.18.8.2 ttl 64
ip link set dev gre17 mtu 1476 up
ip addr replace 10.100.0.34/31 dev gre17
ip link del gre18 2>/dev/null; ip tunnel add gre18 mode gre local 198.18.1.2 remote 198.18.9.2 ttl 64
ip link set dev gre18 mtu 1476 up
ip addr replace 10.100.0.36/31 dev gre18
ip link del gre21 2>/dev/null; ip tunnel add gre21 mode gre local 198.18.1.2 remote 198.18.10.2 ttl 64
ip link set dev gre21 mtu 1476 up
ip addr replace 10.100.0.42/31 dev gre21
ip link del gre22 2>/dev/null; ip tunnel add gre22 mode gre local 198.18.1.2 remote 198.18.11.2 ttl 64
ip link set dev gre22 mtu 1476 up
ip addr replace 10.100.0.44/31 dev gre22
ip link del gre25 2>/dev/null; ip tunnel add gre25 mode gre local 198.18.1.2 remote 198.18.12.2 ttl 64
ip link set dev gre25 mtu 1476 up
ip addr replace 10.100.0.50/31 dev gre25
ip link del gre26 2>/dev/null; ip tunnel add gre26 mode gre local 198.18.1.2 remote 198.18.13.2 ttl 64
ip link set dev gre26 mtu 1476 up
ip addr replace 10.100.0.52/31 dev gre26
ip link del gre29 2>/dev/null; ip tunnel add gre29 mode gre local 198.18.1.2 remote 198.18.14.2 ttl 64
ip link set dev gre29 mtu 1476 up
ip addr replace 10.100.0.58/31 dev gre29
ip link del gre31 2>/dev/null; ip tunnel add gre31 mode gre local 198.18.1.2 remote 198.18.15.2 ttl 64
ip link set dev gre31 mtu 1476 up
ip addr replace 10.100.0.62/31 dev gre31
ip link del gre32 2>/dev/null; ip tunnel add gre32 mode gre local 198.18.1.2 remote 198.18.16.2 ttl 64
ip link set dev gre32 mtu 1476 up
ip addr replace 10.100.0.64/31 dev gre32
ip link del gre35 2>/dev/null; ip tunnel add gre35 mode gre local 198.18.1.2 remote 198.18.17.2 ttl 64
ip link set dev gre35 mtu 1476 up
ip addr replace 10.100.0.70/31 dev gre35
ip link del gre36 2>/dev/null; ip tunnel add gre36 mode gre local 198.18.1.2 remote 198.18.18.2 ttl 64
ip link set dev gre36 mtu 1476 up
ip addr replace 10.100.0.72/31 dev gre36
ip link del gre39 2>/dev/null; ip tunnel add gre39 mode gre local 198.18.1.2 remote 198.18.19.2 ttl 64
ip link set dev gre39 mtu 1476 up
ip addr replace 10.100.0.78/31 dev gre39
ip link del gre40 2>/dev/null; ip tunnel add gre40 mode gre local 198.18.1.2 remote 198.18.20.2 ttl 64
ip link set dev gre40 mtu 1476 up
ip addr replace 10.100.0.80/31 dev gre40
ip link del gre43 2>/dev/null; ip tunnel add gre43 mode gre local 198.18.1.2 remote 198.18.21.2 ttl 64
ip link set dev gre43 mtu 1476 up
ip addr replace 10.100.0.86/31 dev gre43
ip link del gre45 2>/dev/null; ip tunnel add gre45 mode gre local 198.18.1.2 remote 198.18.22.2 ttl 64
ip link set dev gre45 mtu 1476 up
ip addr replace 10.100.0.90/31 dev gre45
ip link del gre46 2>/dev/null; ip tunnel add gre46 mode gre local 198.18.1.2 remote 198.18.23.2 ttl 64
ip link set dev gre46 mtu 1476 up
ip addr replace 10.100.0.92/31 dev gre46
ip link del gre49 2>/dev/null; ip tunnel add gre49 mode gre local 198.18.1.2 remote 198.18.24.2 ttl 64
ip link set dev gre49 mtu 1476 up
ip addr replace 10.100.0.98/31 dev gre49
ip link del gre50 2>/dev/null; ip tunnel add gre50 mode gre local 198.18.1.2 remote 198.18.25.2 ttl 64
ip link set dev gre50 mtu 1476 up
ip addr replace 10.100.0.100/31 dev gre50
ip link del gre53 2>/dev/null; ip tunnel add gre53 mode gre local 198.18.1.2 remote 198.18.26.2 ttl 64
ip link set dev gre53 mtu 1476 up
ip addr replace 10.100.0.106/31 dev gre53
ip link del gre54 2>/dev/null; ip tunnel add gre54 mode gre local 198.18.1.2 remote 198.18.27.2 ttl 64
ip link set dev gre54 mtu 1476 up
ip addr replace 10.100.0.108/31 dev gre54
ip link del gre57 2>/dev/null; ip tunnel add gre57 mode gre local 198.18.1.2 remote 198.18.28.2 ttl 64
ip link set dev gre57 mtu 1476 up
ip addr replace 10.100.0.114/31 dev gre57
ip link del gre59 2>/dev/null; ip tunnel add gre59 mode gre local 198.18.1.2 remote 198.18.29.2 ttl 64
ip link set dev gre59 mtu 1476 up
ip addr replace 10.100.0.118/31 dev gre59
ip link del gre60 2>/dev/null; ip tunnel add gre60 mode gre local 198.18.1.2 remote 198.18.30.2 ttl 64
ip link set dev gre60 mtu 1476 up
ip addr replace 10.100.0.120/31 dev gre60
ip link del gre63 2>/dev/null; ip tunnel add gre63 mode gre local 198.18.1.2 remote 198.18.31.2 ttl 64
ip link set dev gre63 mtu 1476 up
ip addr replace 10.100.0.126/31 dev gre63
ip link del gre64 2>/dev/null; ip tunnel add gre64 mode gre local 198.18.1.2 remote 198.18.32.2 ttl 64
ip link set dev gre64 mtu 1476 up
ip addr replace 10.100.0.128/31 dev gre64
ip link del gre67 2>/dev/null; ip tunnel add gre67 mode gre local 198.18.1.2 remote 198.18.33.2 ttl 64
ip link set dev gre67 mtu 1476 up
ip addr replace 10.100.0.134/31 dev gre67
ip link del gre68 2>/dev/null; ip tunnel add gre68 mode gre local 198.18.1.2 remote 198.18.34.2 ttl 64
ip link set dev gre68 mtu 1476 up
ip addr replace 10.100.0.136/31 dev gre68
ip link del gre71 2>/dev/null; ip tunnel add gre71 mode gre local 198.18.1.2 remote 198.18.35.2 ttl 64
ip link set dev gre71 mtu 1476 up
ip addr replace 10.100.0.142/31 dev gre71
ip link del gre73 2>/dev/null; ip tunnel add gre73 mode gre local 198.18.1.2 remote 198.18.36.2 ttl 64
ip link set dev gre73 mtu 1476 up
ip addr replace 10.100.0.146/31 dev gre73
ip link del gre74 2>/dev/null; ip tunnel add gre74 mode gre local 198.18.1.2 remote 198.18.37.2 ttl 64
ip link set dev gre74 mtu 1476 up
ip addr replace 10.100.0.148/31 dev gre74
ip link del gre77 2>/dev/null; ip tunnel add gre77 mode gre local 198.18.1.2 remote 198.18.38.2 ttl 64
ip link set dev gre77 mtu 1476 up
ip addr replace 10.100.0.154/31 dev gre77
ip link del gre78 2>/dev/null; ip tunnel add gre78 mode gre local 198.18.1.2 remote 198.18.39.2 ttl 64
ip link set dev gre78 mtu 1476 up
ip addr replace 10.100.0.156/31 dev gre78
ip link del gre81 2>/dev/null; ip tunnel add gre81 mode gre local 198.18.1.2 remote 198.18.40.2 ttl 64
ip link set dev gre81 mtu 1476 up
ip addr replace 10.100.0.162/31 dev gre81
ip link del gre82 2>/dev/null; ip tunnel add gre82 mode gre local 198.18.1.2 remote 198.18.41.2 ttl 64
ip link set dev gre82 mtu 1476 up
ip addr replace 10.100.0.164/31 dev gre82
ip link del gre85 2>/dev/null; ip tunnel add gre85 mode gre local 198.18.1.2 remote 198.18.42.2 ttl 64
ip link set dev gre85 mtu 1476 up
ip addr replace 10.100.0.170/31 dev gre85
ip link del gre87 2>/dev/null; ip tunnel add gre87 mode gre local 198.18.1.2 remote 198.18.43.2 ttl 64
ip link set dev gre87 mtu 1476 up
ip addr replace 10.100.0.174/31 dev gre87
ip link del gre88 2>/dev/null; ip tunnel add gre88 mode gre local 198.18.1.2 remote 198.18.44.2 ttl 64
ip link set dev gre88 mtu 1476 up
ip addr replace 10.100.0.176/31 dev gre88
ip link del gre91 2>/dev/null; ip tunnel add gre91 mode gre local 198.18.1.2 remote 198.18.45.2 ttl 64
ip link set dev gre91 mtu 1476 up
ip addr replace 10.100.0.182/31 dev gre91
ip link del gre92 2>/dev/null; ip tunnel add gre92 mode gre local 198.18.1.2 remote 198.18.46.2 ttl 64
ip link set dev gre92 mtu 1476 up
ip addr replace 10.100.0.184/31 dev gre92
ip link del gre95 2>/dev/null; ip tunnel add gre95 mode gre local 198.18.1.2 remote 198.18.47.2 ttl 64
ip link set dev gre95 mtu 1476 up
ip addr replace 10.100.0.190/31 dev gre95
ip link del gre96 2>/dev/null; ip tunnel add gre96 mode gre local 198.18.1.2 remote 198.18.48.2 ttl 64
ip link set dev gre96 mtu 1476 up
ip addr replace 10.100.0.192/31 dev gre96
ip link del gre99 2>/dev/null; ip tunnel add gre99 mode gre local 198.18.1.2 remote 198.18.49.2 ttl 64
ip link set dev gre99 mtu 1476 up
ip addr replace 10.100.0.198/31 dev gre99
pkill -x keepalived; sleep 0.2
echo backup > /run/gwos/ha_state
sh /etc/gwos/ha-apply.sh
keepalived -f /etc/gwos/keepalived.conf -p /run/gwos/keepalived.pid -r /run/gwos/vrrp.pid --log-facility=3
pkill -x softflowd; sleep 0.2
softflowd -i 1:eth1 -n 192.168.250.1:2055 -v 5 -s 100 -t maxlife=15 -t expint=5 -t tcp=10 -t udp=10 -t icmp=10 -t general=10 -t tcp.fin=5 -t tcp.rst=5 -p /run/softflowd.eth1.pid -c /run/softflowd.eth1.ctl inbound
softflowd -i 2:eth2 -n 192.168.250.1:2055 -v 5 -s 100 -t maxlife=15 -t expint=5 -t tcp=10 -t udp=10 -t icmp=10 -t general=10 -t tcp.fin=5 -t tcp.rst=5 -p /run/softflowd.eth2.pid -c /run/softflowd.eth2.ctl inbound
true
