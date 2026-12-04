#!/bin/sh
# boot script for aaa-2 (generated)
mkdir -p /run/gwos
for i in eth1 eth2; do
  n=0; while [ ! -e /sys/class/net/$i ] && [ $n -lt 300 ]; do sleep 0.2; n=$((n+1)); done
  ethtool -K $i tso off gso off gro off >/dev/null 2>&1
  ip link set dev $i mtu 1500
  tc qdisc replace dev $i root netem delay 1ms rate 100mbit limit 200
done
sysctl -qw net.ipv4.igmp_max_memberships=1024 net.ipv4.ip_forward=1 net.ipv4.conf.all.rp_filter=0 net.ipv4.conf.default.rp_filter=0
ip addr replace 10.255.0.4/32 dev lo
ip addr replace 172.16.2.3/24 dev eth1
ip addr replace 198.18.4.2/30 dev eth2
ip link set dev eth2 up
sh /etc/gwos/routes.sh
ip link del gre2 2>/dev/null; ip tunnel add gre2 mode gre local 198.18.4.2 remote 198.18.1.2 ttl 64
ip link set dev gre2 mtu 1476 up
ip addr replace 10.100.0.5/31 dev gre2
ip link del gre4 2>/dev/null; ip tunnel add gre4 mode gre local 198.18.4.2 remote 198.18.2.2 ttl 64
ip link set dev gre4 mtu 1476 up
ip addr replace 10.100.0.9/31 dev gre4
ip link del gre13 2>/dev/null; ip tunnel add gre13 mode gre local 198.18.4.2 remote 198.18.5.2 ttl 64
ip link set dev gre13 mtu 1476 up
ip addr replace 10.100.0.26/31 dev gre13
ip link del gre14 2>/dev/null; ip tunnel add gre14 mode gre local 198.18.4.2 remote 198.18.6.2 ttl 64
ip link set dev gre14 mtu 1476 up
ip addr replace 10.100.0.28/31 dev gre14
ip link del gre103 2>/dev/null; ip tunnel add gre103 mode gre local 198.18.4.2 remote 198.18.8.2 ttl 64
ip link set dev gre103 mtu 1476 up
ip addr replace 10.100.0.206/31 dev gre103
ip link del gre104 2>/dev/null; ip tunnel add gre104 mode gre local 198.18.4.2 remote 198.18.9.2 ttl 64
ip link set dev gre104 mtu 1476 up
ip addr replace 10.100.0.208/31 dev gre104
ip link del gre107 2>/dev/null; ip tunnel add gre107 mode gre local 198.18.4.2 remote 198.18.10.2 ttl 64
ip link set dev gre107 mtu 1476 up
ip addr replace 10.100.0.214/31 dev gre107
ip link del gre108 2>/dev/null; ip tunnel add gre108 mode gre local 198.18.4.2 remote 198.18.11.2 ttl 64
ip link set dev gre108 mtu 1476 up
ip addr replace 10.100.0.216/31 dev gre108
ip link del gre111 2>/dev/null; ip tunnel add gre111 mode gre local 198.18.4.2 remote 198.18.12.2 ttl 64
ip link set dev gre111 mtu 1476 up
ip addr replace 10.100.0.222/31 dev gre111
ip link del gre112 2>/dev/null; ip tunnel add gre112 mode gre local 198.18.4.2 remote 198.18.13.2 ttl 64
ip link set dev gre112 mtu 1476 up
ip addr replace 10.100.0.224/31 dev gre112
ip link del gre114 2>/dev/null; ip tunnel add gre114 mode gre local 198.18.4.2 remote 198.18.14.2 ttl 64
ip link set dev gre114 mtu 1476 up
ip addr replace 10.100.0.228/31 dev gre114
ip link del gre117 2>/dev/null; ip tunnel add gre117 mode gre local 198.18.4.2 remote 198.18.15.2 ttl 64
ip link set dev gre117 mtu 1476 up
ip addr replace 10.100.0.234/31 dev gre117
ip link del gre118 2>/dev/null; ip tunnel add gre118 mode gre local 198.18.4.2 remote 198.18.16.2 ttl 64
ip link set dev gre118 mtu 1476 up
ip addr replace 10.100.0.236/31 dev gre118
ip link del gre121 2>/dev/null; ip tunnel add gre121 mode gre local 198.18.4.2 remote 198.18.17.2 ttl 64
ip link set dev gre121 mtu 1476 up
ip addr replace 10.100.0.242/31 dev gre121
ip link del gre122 2>/dev/null; ip tunnel add gre122 mode gre local 198.18.4.2 remote 198.18.18.2 ttl 64
ip link set dev gre122 mtu 1476 up
ip addr replace 10.100.0.244/31 dev gre122
ip link del gre125 2>/dev/null; ip tunnel add gre125 mode gre local 198.18.4.2 remote 198.18.19.2 ttl 64
ip link set dev gre125 mtu 1476 up
ip addr replace 10.100.0.250/31 dev gre125
ip link del gre126 2>/dev/null; ip tunnel add gre126 mode gre local 198.18.4.2 remote 198.18.20.2 ttl 64
ip link set dev gre126 mtu 1476 up
ip addr replace 10.100.0.252/31 dev gre126
ip link del gre128 2>/dev/null; ip tunnel add gre128 mode gre local 198.18.4.2 remote 198.18.21.2 ttl 64
ip link set dev gre128 mtu 1476 up
ip addr replace 10.100.1.0/31 dev gre128
ip link del gre131 2>/dev/null; ip tunnel add gre131 mode gre local 198.18.4.2 remote 198.18.22.2 ttl 64
ip link set dev gre131 mtu 1476 up
ip addr replace 10.100.1.6/31 dev gre131
ip link del gre132 2>/dev/null; ip tunnel add gre132 mode gre local 198.18.4.2 remote 198.18.23.2 ttl 64
ip link set dev gre132 mtu 1476 up
ip addr replace 10.100.1.8/31 dev gre132
ip link del gre135 2>/dev/null; ip tunnel add gre135 mode gre local 198.18.4.2 remote 198.18.24.2 ttl 64
ip link set dev gre135 mtu 1476 up
ip addr replace 10.100.1.14/31 dev gre135
ip link del gre136 2>/dev/null; ip tunnel add gre136 mode gre local 198.18.4.2 remote 198.18.25.2 ttl 64
ip link set dev gre136 mtu 1476 up
ip addr replace 10.100.1.16/31 dev gre136
ip link del gre139 2>/dev/null; ip tunnel add gre139 mode gre local 198.18.4.2 remote 198.18.26.2 ttl 64
ip link set dev gre139 mtu 1476 up
ip addr replace 10.100.1.22/31 dev gre139
ip link del gre140 2>/dev/null; ip tunnel add gre140 mode gre local 198.18.4.2 remote 198.18.27.2 ttl 64
ip link set dev gre140 mtu 1476 up
ip addr replace 10.100.1.24/31 dev gre140
ip link del gre142 2>/dev/null; ip tunnel add gre142 mode gre local 198.18.4.2 remote 198.18.28.2 ttl 64
ip link set dev gre142 mtu 1476 up
ip addr replace 10.100.1.28/31 dev gre142
ip link del gre145 2>/dev/null; ip tunnel add gre145 mode gre local 198.18.4.2 remote 198.18.29.2 ttl 64
ip link set dev gre145 mtu 1476 up
ip addr replace 10.100.1.34/31 dev gre145
ip link del gre146 2>/dev/null; ip tunnel add gre146 mode gre local 198.18.4.2 remote 198.18.30.2 ttl 64
ip link set dev gre146 mtu 1476 up
ip addr replace 10.100.1.36/31 dev gre146
ip link del gre149 2>/dev/null; ip tunnel add gre149 mode gre local 198.18.4.2 remote 198.18.31.2 ttl 64
ip link set dev gre149 mtu 1476 up
ip addr replace 10.100.1.42/31 dev gre149
ip link del gre150 2>/dev/null; ip tunnel add gre150 mode gre local 198.18.4.2 remote 198.18.32.2 ttl 64
ip link set dev gre150 mtu 1476 up
ip addr replace 10.100.1.44/31 dev gre150
ip link del gre153 2>/dev/null; ip tunnel add gre153 mode gre local 198.18.4.2 remote 198.18.33.2 ttl 64
ip link set dev gre153 mtu 1476 up
ip addr replace 10.100.1.50/31 dev gre153
ip link del gre154 2>/dev/null; ip tunnel add gre154 mode gre local 198.18.4.2 remote 198.18.34.2 ttl 64
ip link set dev gre154 mtu 1476 up
ip addr replace 10.100.1.52/31 dev gre154
ip link del gre156 2>/dev/null; ip tunnel add gre156 mode gre local 198.18.4.2 remote 198.18.35.2 ttl 64
ip link set dev gre156 mtu 1476 up
ip addr replace 10.100.1.56/31 dev gre156
ip link del gre159 2>/dev/null; ip tunnel add gre159 mode gre local 198.18.4.2 remote 198.18.36.2 ttl 64
ip link set dev gre159 mtu 1476 up
ip addr replace 10.100.1.62/31 dev gre159
ip link del gre160 2>/dev/null; ip tunnel add gre160 mode gre local 198.18.4.2 remote 198.18.37.2 ttl 64
ip link set dev gre160 mtu 1476 up
ip addr replace 10.100.1.64/31 dev gre160
ip link del gre163 2>/dev/null; ip tunnel add gre163 mode gre local 198.18.4.2 remote 198.18.38.2 ttl 64
ip link set dev gre163 mtu 1476 up
ip addr replace 10.100.1.70/31 dev gre163
ip link del gre164 2>/dev/null; ip tunnel add gre164 mode gre local 198.18.4.2 remote 198.18.39.2 ttl 64
ip link set dev gre164 mtu 1476 up
ip addr replace 10.100.1.72/31 dev gre164
ip link del gre167 2>/dev/null; ip tunnel add gre167 mode gre local 198.18.4.2 remote 198.18.40.2 ttl 64
ip link set dev gre167 mtu 1476 up
ip addr replace 10.100.1.78/31 dev gre167
ip link del gre168 2>/dev/null; ip tunnel add gre168 mode gre local 198.18.4.2 remote 198.18.41.2 ttl 64
ip link set dev gre168 mtu 1476 up
ip addr replace 10.100.1.80/31 dev gre168
ip link del gre170 2>/dev/null; ip tunnel add gre170 mode gre local 198.18.4.2 remote 198.18.42.2 ttl 64
ip link set dev gre170 mtu 1476 up
ip addr replace 10.100.1.84/31 dev gre170
ip link del gre173 2>/dev/null; ip tunnel add gre173 mode gre local 198.18.4.2 remote 198.18.43.2 ttl 64
ip link set dev gre173 mtu 1476 up
ip addr replace 10.100.1.90/31 dev gre173
ip link del gre174 2>/dev/null; ip tunnel add gre174 mode gre local 198.18.4.2 remote 198.18.44.2 ttl 64
ip link set dev gre174 mtu 1476 up
ip addr replace 10.100.1.92/31 dev gre174
ip link del gre177 2>/dev/null; ip tunnel add gre177 mode gre local 198.18.4.2 remote 198.18.45.2 ttl 64
ip link set dev gre177 mtu 1476 up
ip addr replace 10.100.1.98/31 dev gre177
ip link del gre178 2>/dev/null; ip tunnel add gre178 mode gre local 198.18.4.2 remote 198.18.46.2 ttl 64
ip link set dev gre178 mtu 1476 up
ip addr replace 10.100.1.100/31 dev gre178
ip link del gre181 2>/dev/null; ip tunnel add gre181 mode gre local 198.18.4.2 remote 198.18.47.2 ttl 64
ip link set dev gre181 mtu 1476 up
ip addr replace 10.100.1.106/31 dev gre181
ip link del gre182 2>/dev/null; ip tunnel add gre182 mode gre local 198.18.4.2 remote 198.18.48.2 ttl 64
ip link set dev gre182 mtu 1476 up
ip addr replace 10.100.1.108/31 dev gre182
ip link del gre184 2>/dev/null; ip tunnel add gre184 mode gre local 198.18.4.2 remote 198.18.49.2 ttl 64
ip link set dev gre184 mtu 1476 up
ip addr replace 10.100.1.112/31 dev gre184
pkill -x keepalived; sleep 0.2
echo backup > /run/gwos/ha_state
sh /etc/gwos/ha-apply.sh
keepalived -f /etc/gwos/keepalived.conf -p /run/gwos/keepalived.pid -r /run/gwos/vrrp.pid --log-facility=3
pkill -x softflowd; sleep 0.2
softflowd -i 1:eth1 -n 192.168.250.1:2055 -v 5 -s 100 -t maxlife=15 -t expint=5 -t tcp=10 -t udp=10 -t icmp=10 -t general=10 -t tcp.fin=5 -t tcp.rst=5 -p /run/softflowd.eth1.pid -c /run/softflowd.eth1.ctl inbound
softflowd -i 2:eth2 -n 192.168.250.1:2055 -v 5 -s 100 -t maxlife=15 -t expint=5 -t tcp=10 -t udp=10 -t icmp=10 -t general=10 -t tcp.fin=5 -t tcp.rst=5 -p /run/softflowd.eth2.pid -c /run/softflowd.eth2.ctl inbound
true
