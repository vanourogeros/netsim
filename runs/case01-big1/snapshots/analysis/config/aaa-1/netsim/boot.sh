#!/bin/sh
# boot script for aaa-1 (generated)
mkdir -p /run/gwos
for i in eth1 eth2; do
  n=0; while [ ! -e /sys/class/net/$i ] && [ $n -lt 300 ]; do sleep 0.2; n=$((n+1)); done
  ethtool -K $i tso off gso off gro off >/dev/null 2>&1
  ip link set dev $i mtu 1500
  tc qdisc replace dev $i root netem delay 1ms rate 100mbit limit 200
done
sysctl -qw net.ipv4.igmp_max_memberships=1024 net.ipv4.ip_forward=1 net.ipv4.conf.all.rp_filter=0 net.ipv4.conf.default.rp_filter=0
ip addr replace 10.255.0.3/32 dev lo
ip addr replace 172.16.2.2/24 dev eth1
ip addr replace 198.18.3.2/30 dev eth2
ip link set dev eth2 up
sh /etc/gwos/routes.sh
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
ip link del gre101 2>/dev/null; ip tunnel add gre101 mode gre local 198.18.3.2 remote 198.18.8.2 ttl 64
ip link set dev gre101 mtu 1476 up
ip addr replace 10.100.0.202/31 dev gre101
ip link del gre102 2>/dev/null; ip tunnel add gre102 mode gre local 198.18.3.2 remote 198.18.9.2 ttl 64
ip link set dev gre102 mtu 1476 up
ip addr replace 10.100.0.204/31 dev gre102
ip link del gre105 2>/dev/null; ip tunnel add gre105 mode gre local 198.18.3.2 remote 198.18.10.2 ttl 64
ip link set dev gre105 mtu 1476 up
ip addr replace 10.100.0.210/31 dev gre105
ip link del gre106 2>/dev/null; ip tunnel add gre106 mode gre local 198.18.3.2 remote 198.18.11.2 ttl 64
ip link set dev gre106 mtu 1476 up
ip addr replace 10.100.0.212/31 dev gre106
ip link del gre109 2>/dev/null; ip tunnel add gre109 mode gre local 198.18.3.2 remote 198.18.12.2 ttl 64
ip link set dev gre109 mtu 1476 up
ip addr replace 10.100.0.218/31 dev gre109
ip link del gre110 2>/dev/null; ip tunnel add gre110 mode gre local 198.18.3.2 remote 198.18.13.2 ttl 64
ip link set dev gre110 mtu 1476 up
ip addr replace 10.100.0.220/31 dev gre110
ip link del gre113 2>/dev/null; ip tunnel add gre113 mode gre local 198.18.3.2 remote 198.18.14.2 ttl 64
ip link set dev gre113 mtu 1476 up
ip addr replace 10.100.0.226/31 dev gre113
ip link del gre115 2>/dev/null; ip tunnel add gre115 mode gre local 198.18.3.2 remote 198.18.15.2 ttl 64
ip link set dev gre115 mtu 1476 up
ip addr replace 10.100.0.230/31 dev gre115
ip link del gre116 2>/dev/null; ip tunnel add gre116 mode gre local 198.18.3.2 remote 198.18.16.2 ttl 64
ip link set dev gre116 mtu 1476 up
ip addr replace 10.100.0.232/31 dev gre116
ip link del gre119 2>/dev/null; ip tunnel add gre119 mode gre local 198.18.3.2 remote 198.18.17.2 ttl 64
ip link set dev gre119 mtu 1476 up
ip addr replace 10.100.0.238/31 dev gre119
ip link del gre120 2>/dev/null; ip tunnel add gre120 mode gre local 198.18.3.2 remote 198.18.18.2 ttl 64
ip link set dev gre120 mtu 1476 up
ip addr replace 10.100.0.240/31 dev gre120
ip link del gre123 2>/dev/null; ip tunnel add gre123 mode gre local 198.18.3.2 remote 198.18.19.2 ttl 64
ip link set dev gre123 mtu 1476 up
ip addr replace 10.100.0.246/31 dev gre123
ip link del gre124 2>/dev/null; ip tunnel add gre124 mode gre local 198.18.3.2 remote 198.18.20.2 ttl 64
ip link set dev gre124 mtu 1476 up
ip addr replace 10.100.0.248/31 dev gre124
ip link del gre127 2>/dev/null; ip tunnel add gre127 mode gre local 198.18.3.2 remote 198.18.21.2 ttl 64
ip link set dev gre127 mtu 1476 up
ip addr replace 10.100.0.254/31 dev gre127
ip link del gre129 2>/dev/null; ip tunnel add gre129 mode gre local 198.18.3.2 remote 198.18.22.2 ttl 64
ip link set dev gre129 mtu 1476 up
ip addr replace 10.100.1.2/31 dev gre129
ip link del gre130 2>/dev/null; ip tunnel add gre130 mode gre local 198.18.3.2 remote 198.18.23.2 ttl 64
ip link set dev gre130 mtu 1476 up
ip addr replace 10.100.1.4/31 dev gre130
ip link del gre133 2>/dev/null; ip tunnel add gre133 mode gre local 198.18.3.2 remote 198.18.24.2 ttl 64
ip link set dev gre133 mtu 1476 up
ip addr replace 10.100.1.10/31 dev gre133
ip link del gre134 2>/dev/null; ip tunnel add gre134 mode gre local 198.18.3.2 remote 198.18.25.2 ttl 64
ip link set dev gre134 mtu 1476 up
ip addr replace 10.100.1.12/31 dev gre134
ip link del gre137 2>/dev/null; ip tunnel add gre137 mode gre local 198.18.3.2 remote 198.18.26.2 ttl 64
ip link set dev gre137 mtu 1476 up
ip addr replace 10.100.1.18/31 dev gre137
ip link del gre138 2>/dev/null; ip tunnel add gre138 mode gre local 198.18.3.2 remote 198.18.27.2 ttl 64
ip link set dev gre138 mtu 1476 up
ip addr replace 10.100.1.20/31 dev gre138
ip link del gre141 2>/dev/null; ip tunnel add gre141 mode gre local 198.18.3.2 remote 198.18.28.2 ttl 64
ip link set dev gre141 mtu 1476 up
ip addr replace 10.100.1.26/31 dev gre141
ip link del gre143 2>/dev/null; ip tunnel add gre143 mode gre local 198.18.3.2 remote 198.18.29.2 ttl 64
ip link set dev gre143 mtu 1476 up
ip addr replace 10.100.1.30/31 dev gre143
ip link del gre144 2>/dev/null; ip tunnel add gre144 mode gre local 198.18.3.2 remote 198.18.30.2 ttl 64
ip link set dev gre144 mtu 1476 up
ip addr replace 10.100.1.32/31 dev gre144
ip link del gre147 2>/dev/null; ip tunnel add gre147 mode gre local 198.18.3.2 remote 198.18.31.2 ttl 64
ip link set dev gre147 mtu 1476 up
ip addr replace 10.100.1.38/31 dev gre147
ip link del gre148 2>/dev/null; ip tunnel add gre148 mode gre local 198.18.3.2 remote 198.18.32.2 ttl 64
ip link set dev gre148 mtu 1476 up
ip addr replace 10.100.1.40/31 dev gre148
ip link del gre151 2>/dev/null; ip tunnel add gre151 mode gre local 198.18.3.2 remote 198.18.33.2 ttl 64
ip link set dev gre151 mtu 1476 up
ip addr replace 10.100.1.46/31 dev gre151
ip link del gre152 2>/dev/null; ip tunnel add gre152 mode gre local 198.18.3.2 remote 198.18.34.2 ttl 64
ip link set dev gre152 mtu 1476 up
ip addr replace 10.100.1.48/31 dev gre152
ip link del gre155 2>/dev/null; ip tunnel add gre155 mode gre local 198.18.3.2 remote 198.18.35.2 ttl 64
ip link set dev gre155 mtu 1476 up
ip addr replace 10.100.1.54/31 dev gre155
ip link del gre157 2>/dev/null; ip tunnel add gre157 mode gre local 198.18.3.2 remote 198.18.36.2 ttl 64
ip link set dev gre157 mtu 1476 up
ip addr replace 10.100.1.58/31 dev gre157
ip link del gre158 2>/dev/null; ip tunnel add gre158 mode gre local 198.18.3.2 remote 198.18.37.2 ttl 64
ip link set dev gre158 mtu 1476 up
ip addr replace 10.100.1.60/31 dev gre158
ip link del gre161 2>/dev/null; ip tunnel add gre161 mode gre local 198.18.3.2 remote 198.18.38.2 ttl 64
ip link set dev gre161 mtu 1476 up
ip addr replace 10.100.1.66/31 dev gre161
ip link del gre162 2>/dev/null; ip tunnel add gre162 mode gre local 198.18.3.2 remote 198.18.39.2 ttl 64
ip link set dev gre162 mtu 1476 up
ip addr replace 10.100.1.68/31 dev gre162
ip link del gre165 2>/dev/null; ip tunnel add gre165 mode gre local 198.18.3.2 remote 198.18.40.2 ttl 64
ip link set dev gre165 mtu 1476 up
ip addr replace 10.100.1.74/31 dev gre165
ip link del gre166 2>/dev/null; ip tunnel add gre166 mode gre local 198.18.3.2 remote 198.18.41.2 ttl 64
ip link set dev gre166 mtu 1476 up
ip addr replace 10.100.1.76/31 dev gre166
ip link del gre169 2>/dev/null; ip tunnel add gre169 mode gre local 198.18.3.2 remote 198.18.42.2 ttl 64
ip link set dev gre169 mtu 1476 up
ip addr replace 10.100.1.82/31 dev gre169
ip link del gre171 2>/dev/null; ip tunnel add gre171 mode gre local 198.18.3.2 remote 198.18.43.2 ttl 64
ip link set dev gre171 mtu 1476 up
ip addr replace 10.100.1.86/31 dev gre171
ip link del gre172 2>/dev/null; ip tunnel add gre172 mode gre local 198.18.3.2 remote 198.18.44.2 ttl 64
ip link set dev gre172 mtu 1476 up
ip addr replace 10.100.1.88/31 dev gre172
ip link del gre175 2>/dev/null; ip tunnel add gre175 mode gre local 198.18.3.2 remote 198.18.45.2 ttl 64
ip link set dev gre175 mtu 1476 up
ip addr replace 10.100.1.94/31 dev gre175
ip link del gre176 2>/dev/null; ip tunnel add gre176 mode gre local 198.18.3.2 remote 198.18.46.2 ttl 64
ip link set dev gre176 mtu 1476 up
ip addr replace 10.100.1.96/31 dev gre176
ip link del gre179 2>/dev/null; ip tunnel add gre179 mode gre local 198.18.3.2 remote 198.18.47.2 ttl 64
ip link set dev gre179 mtu 1476 up
ip addr replace 10.100.1.102/31 dev gre179
ip link del gre180 2>/dev/null; ip tunnel add gre180 mode gre local 198.18.3.2 remote 198.18.48.2 ttl 64
ip link set dev gre180 mtu 1476 up
ip addr replace 10.100.1.104/31 dev gre180
ip link del gre183 2>/dev/null; ip tunnel add gre183 mode gre local 198.18.3.2 remote 198.18.49.2 ttl 64
ip link set dev gre183 mtu 1476 up
ip addr replace 10.100.1.110/31 dev gre183
pkill -x keepalived; sleep 0.2
echo backup > /run/gwos/ha_state
sh /etc/gwos/ha-apply.sh
keepalived -f /etc/gwos/keepalived.conf -p /run/gwos/keepalived.pid -r /run/gwos/vrrp.pid --log-facility=3
pkill -x softflowd; sleep 0.2
softflowd -i 1:eth1 -n 192.168.250.1:2055 -v 5 -s 100 -t maxlife=15 -t expint=5 -t tcp=10 -t udp=10 -t icmp=10 -t general=10 -t tcp.fin=5 -t tcp.rst=5 -p /run/softflowd.eth1.pid -c /run/softflowd.eth1.ctl inbound
softflowd -i 2:eth2 -n 192.168.250.1:2055 -v 5 -s 100 -t maxlife=15 -t expint=5 -t tcp=10 -t udp=10 -t icmp=10 -t general=10 -t tcp.fin=5 -t tcp.rst=5 -p /run/softflowd.eth2.pid -c /run/softflowd.eth2.ctl inbound
true
tc qdisc add dev gre1 ingress 2>/dev/null; tc filter add dev gre1 parent ffff: pref 100 protocol ip u32 match ip protocol 89 0xff match u8 2 0xff at 21 action drop # local change 0
tc qdisc add dev gre3 ingress 2>/dev/null; tc filter add dev gre3 parent ffff: pref 101 protocol ip u32 match ip protocol 89 0xff match u8 2 0xff at 21 action drop # local change 1
tc qdisc add dev gre11 ingress 2>/dev/null; tc filter add dev gre11 parent ffff: pref 102 protocol ip u32 match ip protocol 89 0xff match u8 2 0xff at 21 action drop # local change 2
tc qdisc add dev gre12 ingress 2>/dev/null; tc filter add dev gre12 parent ffff: pref 103 protocol ip u32 match ip protocol 89 0xff match u8 2 0xff at 21 action drop # local change 3
tc qdisc add dev gre101 ingress 2>/dev/null; tc filter add dev gre101 parent ffff: pref 106 protocol ip u32 match ip protocol 89 0xff match u8 2 0xff at 21 action drop # local change 6
tc qdisc add dev gre102 ingress 2>/dev/null; tc filter add dev gre102 parent ffff: pref 107 protocol ip u32 match ip protocol 89 0xff match u8 2 0xff at 21 action drop # local change 7
tc qdisc add dev gre105 ingress 2>/dev/null; tc filter add dev gre105 parent ffff: pref 108 protocol ip u32 match ip protocol 89 0xff match u8 2 0xff at 21 action drop # local change 8
tc qdisc add dev gre106 ingress 2>/dev/null; tc filter add dev gre106 parent ffff: pref 109 protocol ip u32 match ip protocol 89 0xff match u8 2 0xff at 21 action drop # local change 9
tc qdisc add dev gre109 ingress 2>/dev/null; tc filter add dev gre109 parent ffff: pref 110 protocol ip u32 match ip protocol 89 0xff match u8 2 0xff at 21 action drop # local change 10
tc qdisc add dev gre110 ingress 2>/dev/null; tc filter add dev gre110 parent ffff: pref 111 protocol ip u32 match ip protocol 89 0xff match u8 2 0xff at 21 action drop # local change 11
tc qdisc add dev gre113 ingress 2>/dev/null; tc filter add dev gre113 parent ffff: pref 112 protocol ip u32 match ip protocol 89 0xff match u8 2 0xff at 21 action drop # local change 12
tc qdisc add dev gre115 ingress 2>/dev/null; tc filter add dev gre115 parent ffff: pref 113 protocol ip u32 match ip protocol 89 0xff match u8 2 0xff at 21 action drop # local change 13
tc qdisc add dev gre116 ingress 2>/dev/null; tc filter add dev gre116 parent ffff: pref 114 protocol ip u32 match ip protocol 89 0xff match u8 2 0xff at 21 action drop # local change 14
tc qdisc add dev gre119 ingress 2>/dev/null; tc filter add dev gre119 parent ffff: pref 115 protocol ip u32 match ip protocol 89 0xff match u8 2 0xff at 21 action drop # local change 15
tc qdisc add dev gre120 ingress 2>/dev/null; tc filter add dev gre120 parent ffff: pref 116 protocol ip u32 match ip protocol 89 0xff match u8 2 0xff at 21 action drop # local change 16
tc qdisc add dev gre123 ingress 2>/dev/null; tc filter add dev gre123 parent ffff: pref 117 protocol ip u32 match ip protocol 89 0xff match u8 2 0xff at 21 action drop # local change 17
tc qdisc add dev gre124 ingress 2>/dev/null; tc filter add dev gre124 parent ffff: pref 118 protocol ip u32 match ip protocol 89 0xff match u8 2 0xff at 21 action drop # local change 18
tc qdisc add dev gre127 ingress 2>/dev/null; tc filter add dev gre127 parent ffff: pref 119 protocol ip u32 match ip protocol 89 0xff match u8 2 0xff at 21 action drop # local change 19
tc qdisc add dev gre129 ingress 2>/dev/null; tc filter add dev gre129 parent ffff: pref 120 protocol ip u32 match ip protocol 89 0xff match u8 2 0xff at 21 action drop # local change 20
tc qdisc add dev gre130 ingress 2>/dev/null; tc filter add dev gre130 parent ffff: pref 121 protocol ip u32 match ip protocol 89 0xff match u8 2 0xff at 21 action drop # local change 21
tc qdisc add dev gre133 ingress 2>/dev/null; tc filter add dev gre133 parent ffff: pref 122 protocol ip u32 match ip protocol 89 0xff match u8 2 0xff at 21 action drop # local change 22
tc qdisc add dev gre134 ingress 2>/dev/null; tc filter add dev gre134 parent ffff: pref 123 protocol ip u32 match ip protocol 89 0xff match u8 2 0xff at 21 action drop # local change 23
tc qdisc add dev gre137 ingress 2>/dev/null; tc filter add dev gre137 parent ffff: pref 124 protocol ip u32 match ip protocol 89 0xff match u8 2 0xff at 21 action drop # local change 24
tc qdisc add dev gre138 ingress 2>/dev/null; tc filter add dev gre138 parent ffff: pref 125 protocol ip u32 match ip protocol 89 0xff match u8 2 0xff at 21 action drop # local change 25
tc qdisc add dev gre141 ingress 2>/dev/null; tc filter add dev gre141 parent ffff: pref 126 protocol ip u32 match ip protocol 89 0xff match u8 2 0xff at 21 action drop # local change 26
tc qdisc add dev gre143 ingress 2>/dev/null; tc filter add dev gre143 parent ffff: pref 127 protocol ip u32 match ip protocol 89 0xff match u8 2 0xff at 21 action drop # local change 27
tc qdisc add dev gre144 ingress 2>/dev/null; tc filter add dev gre144 parent ffff: pref 128 protocol ip u32 match ip protocol 89 0xff match u8 2 0xff at 21 action drop # local change 28
tc qdisc add dev gre147 ingress 2>/dev/null; tc filter add dev gre147 parent ffff: pref 129 protocol ip u32 match ip protocol 89 0xff match u8 2 0xff at 21 action drop # local change 29
tc qdisc add dev gre148 ingress 2>/dev/null; tc filter add dev gre148 parent ffff: pref 130 protocol ip u32 match ip protocol 89 0xff match u8 2 0xff at 21 action drop # local change 30
tc qdisc add dev gre151 ingress 2>/dev/null; tc filter add dev gre151 parent ffff: pref 131 protocol ip u32 match ip protocol 89 0xff match u8 2 0xff at 21 action drop # local change 31
tc qdisc add dev gre152 ingress 2>/dev/null; tc filter add dev gre152 parent ffff: pref 132 protocol ip u32 match ip protocol 89 0xff match u8 2 0xff at 21 action drop # local change 32
tc qdisc add dev gre155 ingress 2>/dev/null; tc filter add dev gre155 parent ffff: pref 133 protocol ip u32 match ip protocol 89 0xff match u8 2 0xff at 21 action drop # local change 33
tc qdisc add dev gre157 ingress 2>/dev/null; tc filter add dev gre157 parent ffff: pref 134 protocol ip u32 match ip protocol 89 0xff match u8 2 0xff at 21 action drop # local change 34
tc qdisc add dev gre158 ingress 2>/dev/null; tc filter add dev gre158 parent ffff: pref 135 protocol ip u32 match ip protocol 89 0xff match u8 2 0xff at 21 action drop # local change 35
tc qdisc add dev gre161 ingress 2>/dev/null; tc filter add dev gre161 parent ffff: pref 136 protocol ip u32 match ip protocol 89 0xff match u8 2 0xff at 21 action drop # local change 36
tc qdisc add dev gre162 ingress 2>/dev/null; tc filter add dev gre162 parent ffff: pref 137 protocol ip u32 match ip protocol 89 0xff match u8 2 0xff at 21 action drop # local change 37
tc qdisc add dev gre165 ingress 2>/dev/null; tc filter add dev gre165 parent ffff: pref 138 protocol ip u32 match ip protocol 89 0xff match u8 2 0xff at 21 action drop # local change 38
tc qdisc add dev gre166 ingress 2>/dev/null; tc filter add dev gre166 parent ffff: pref 139 protocol ip u32 match ip protocol 89 0xff match u8 2 0xff at 21 action drop # local change 39
tc qdisc add dev gre169 ingress 2>/dev/null; tc filter add dev gre169 parent ffff: pref 140 protocol ip u32 match ip protocol 89 0xff match u8 2 0xff at 21 action drop # local change 40
tc qdisc add dev gre171 ingress 2>/dev/null; tc filter add dev gre171 parent ffff: pref 141 protocol ip u32 match ip protocol 89 0xff match u8 2 0xff at 21 action drop # local change 41
tc qdisc add dev gre172 ingress 2>/dev/null; tc filter add dev gre172 parent ffff: pref 142 protocol ip u32 match ip protocol 89 0xff match u8 2 0xff at 21 action drop # local change 42
tc qdisc add dev gre175 ingress 2>/dev/null; tc filter add dev gre175 parent ffff: pref 143 protocol ip u32 match ip protocol 89 0xff match u8 2 0xff at 21 action drop # local change 43
tc qdisc add dev gre176 ingress 2>/dev/null; tc filter add dev gre176 parent ffff: pref 144 protocol ip u32 match ip protocol 89 0xff match u8 2 0xff at 21 action drop # local change 44
tc qdisc add dev gre179 ingress 2>/dev/null; tc filter add dev gre179 parent ffff: pref 145 protocol ip u32 match ip protocol 89 0xff match u8 2 0xff at 21 action drop # local change 45
tc qdisc add dev gre180 ingress 2>/dev/null; tc filter add dev gre180 parent ffff: pref 146 protocol ip u32 match ip protocol 89 0xff match u8 2 0xff at 21 action drop # local change 46
tc qdisc add dev gre183 ingress 2>/dev/null; tc filter add dev gre183 parent ffff: pref 147 protocol ip u32 match ip protocol 89 0xff match u8 2 0xff at 21 action drop # local change 47
