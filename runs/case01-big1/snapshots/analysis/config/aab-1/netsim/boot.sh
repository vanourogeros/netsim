#!/bin/sh
# boot script for aab-1 (generated)
mkdir -p /run/gwos
for i in eth1 eth2; do
  n=0; while [ ! -e /sys/class/net/$i ] && [ $n -lt 300 ]; do sleep 0.2; n=$((n+1)); done
  ethtool -K $i tso off gso off gro off >/dev/null 2>&1
  ip link set dev $i mtu 1500
  tc qdisc replace dev $i root netem delay 1ms rate 100mbit limit 200
done
sysctl -qw net.ipv4.igmp_max_memberships=1024 net.ipv4.ip_forward=1 net.ipv4.conf.all.rp_filter=0 net.ipv4.conf.default.rp_filter=0
ip addr replace 10.255.0.5/32 dev lo
ip addr replace 172.16.3.2/24 dev eth1
ip addr replace 198.18.5.2/30 dev eth2
ip link set dev eth2 up
sh /etc/gwos/routes.sh
ip link del gre5 2>/dev/null; ip tunnel add gre5 mode gre local 198.18.5.2 remote 198.18.1.2 ttl 64
ip link set dev gre5 mtu 1476 up
ip addr replace 10.100.0.11/31 dev gre5
ip link del gre7 2>/dev/null; ip tunnel add gre7 mode gre local 198.18.5.2 remote 198.18.2.2 ttl 64
ip link set dev gre7 mtu 1476 up
ip addr replace 10.100.0.15/31 dev gre7
ip link del gre11 2>/dev/null; ip tunnel add gre11 mode gre local 198.18.5.2 remote 198.18.3.2 ttl 64
ip link set dev gre11 mtu 1476 up
ip addr replace 10.100.0.23/31 dev gre11
ip link del gre13 2>/dev/null; ip tunnel add gre13 mode gre local 198.18.5.2 remote 198.18.4.2 ttl 64
ip link set dev gre13 mtu 1476 up
ip addr replace 10.100.0.27/31 dev gre13
ip link del gre185 2>/dev/null; ip tunnel add gre185 mode gre local 198.18.5.2 remote 198.18.8.2 ttl 64
ip link set dev gre185 mtu 1476 up
ip addr replace 10.100.1.114/31 dev gre185
ip link del gre186 2>/dev/null; ip tunnel add gre186 mode gre local 198.18.5.2 remote 198.18.9.2 ttl 64
ip link set dev gre186 mtu 1476 up
ip addr replace 10.100.1.116/31 dev gre186
ip link del gre189 2>/dev/null; ip tunnel add gre189 mode gre local 198.18.5.2 remote 198.18.10.2 ttl 64
ip link set dev gre189 mtu 1476 up
ip addr replace 10.100.1.122/31 dev gre189
ip link del gre190 2>/dev/null; ip tunnel add gre190 mode gre local 198.18.5.2 remote 198.18.11.2 ttl 64
ip link set dev gre190 mtu 1476 up
ip addr replace 10.100.1.124/31 dev gre190
ip link del gre193 2>/dev/null; ip tunnel add gre193 mode gre local 198.18.5.2 remote 198.18.12.2 ttl 64
ip link set dev gre193 mtu 1476 up
ip addr replace 10.100.1.130/31 dev gre193
ip link del gre194 2>/dev/null; ip tunnel add gre194 mode gre local 198.18.5.2 remote 198.18.13.2 ttl 64
ip link set dev gre194 mtu 1476 up
ip addr replace 10.100.1.132/31 dev gre194
ip link del gre197 2>/dev/null; ip tunnel add gre197 mode gre local 198.18.5.2 remote 198.18.14.2 ttl 64
ip link set dev gre197 mtu 1476 up
ip addr replace 10.100.1.138/31 dev gre197
ip link del gre199 2>/dev/null; ip tunnel add gre199 mode gre local 198.18.5.2 remote 198.18.15.2 ttl 64
ip link set dev gre199 mtu 1476 up
ip addr replace 10.100.1.142/31 dev gre199
ip link del gre200 2>/dev/null; ip tunnel add gre200 mode gre local 198.18.5.2 remote 198.18.16.2 ttl 64
ip link set dev gre200 mtu 1476 up
ip addr replace 10.100.1.144/31 dev gre200
ip link del gre203 2>/dev/null; ip tunnel add gre203 mode gre local 198.18.5.2 remote 198.18.17.2 ttl 64
ip link set dev gre203 mtu 1476 up
ip addr replace 10.100.1.150/31 dev gre203
ip link del gre204 2>/dev/null; ip tunnel add gre204 mode gre local 198.18.5.2 remote 198.18.18.2 ttl 64
ip link set dev gre204 mtu 1476 up
ip addr replace 10.100.1.152/31 dev gre204
ip link del gre207 2>/dev/null; ip tunnel add gre207 mode gre local 198.18.5.2 remote 198.18.19.2 ttl 64
ip link set dev gre207 mtu 1476 up
ip addr replace 10.100.1.158/31 dev gre207
ip link del gre208 2>/dev/null; ip tunnel add gre208 mode gre local 198.18.5.2 remote 198.18.20.2 ttl 64
ip link set dev gre208 mtu 1476 up
ip addr replace 10.100.1.160/31 dev gre208
ip link del gre211 2>/dev/null; ip tunnel add gre211 mode gre local 198.18.5.2 remote 198.18.21.2 ttl 64
ip link set dev gre211 mtu 1476 up
ip addr replace 10.100.1.166/31 dev gre211
ip link del gre213 2>/dev/null; ip tunnel add gre213 mode gre local 198.18.5.2 remote 198.18.22.2 ttl 64
ip link set dev gre213 mtu 1476 up
ip addr replace 10.100.1.170/31 dev gre213
ip link del gre214 2>/dev/null; ip tunnel add gre214 mode gre local 198.18.5.2 remote 198.18.23.2 ttl 64
ip link set dev gre214 mtu 1476 up
ip addr replace 10.100.1.172/31 dev gre214
ip link del gre217 2>/dev/null; ip tunnel add gre217 mode gre local 198.18.5.2 remote 198.18.24.2 ttl 64
ip link set dev gre217 mtu 1476 up
ip addr replace 10.100.1.178/31 dev gre217
ip link del gre218 2>/dev/null; ip tunnel add gre218 mode gre local 198.18.5.2 remote 198.18.25.2 ttl 64
ip link set dev gre218 mtu 1476 up
ip addr replace 10.100.1.180/31 dev gre218
ip link del gre221 2>/dev/null; ip tunnel add gre221 mode gre local 198.18.5.2 remote 198.18.26.2 ttl 64
ip link set dev gre221 mtu 1476 up
ip addr replace 10.100.1.186/31 dev gre221
ip link del gre222 2>/dev/null; ip tunnel add gre222 mode gre local 198.18.5.2 remote 198.18.27.2 ttl 64
ip link set dev gre222 mtu 1476 up
ip addr replace 10.100.1.188/31 dev gre222
ip link del gre225 2>/dev/null; ip tunnel add gre225 mode gre local 198.18.5.2 remote 198.18.28.2 ttl 64
ip link set dev gre225 mtu 1476 up
ip addr replace 10.100.1.194/31 dev gre225
ip link del gre227 2>/dev/null; ip tunnel add gre227 mode gre local 198.18.5.2 remote 198.18.29.2 ttl 64
ip link set dev gre227 mtu 1476 up
ip addr replace 10.100.1.198/31 dev gre227
ip link del gre228 2>/dev/null; ip tunnel add gre228 mode gre local 198.18.5.2 remote 198.18.30.2 ttl 64
ip link set dev gre228 mtu 1476 up
ip addr replace 10.100.1.200/31 dev gre228
ip link del gre231 2>/dev/null; ip tunnel add gre231 mode gre local 198.18.5.2 remote 198.18.31.2 ttl 64
ip link set dev gre231 mtu 1476 up
ip addr replace 10.100.1.206/31 dev gre231
ip link del gre232 2>/dev/null; ip tunnel add gre232 mode gre local 198.18.5.2 remote 198.18.32.2 ttl 64
ip link set dev gre232 mtu 1476 up
ip addr replace 10.100.1.208/31 dev gre232
ip link del gre235 2>/dev/null; ip tunnel add gre235 mode gre local 198.18.5.2 remote 198.18.33.2 ttl 64
ip link set dev gre235 mtu 1476 up
ip addr replace 10.100.1.214/31 dev gre235
ip link del gre236 2>/dev/null; ip tunnel add gre236 mode gre local 198.18.5.2 remote 198.18.34.2 ttl 64
ip link set dev gre236 mtu 1476 up
ip addr replace 10.100.1.216/31 dev gre236
ip link del gre239 2>/dev/null; ip tunnel add gre239 mode gre local 198.18.5.2 remote 198.18.35.2 ttl 64
ip link set dev gre239 mtu 1476 up
ip addr replace 10.100.1.222/31 dev gre239
ip link del gre241 2>/dev/null; ip tunnel add gre241 mode gre local 198.18.5.2 remote 198.18.36.2 ttl 64
ip link set dev gre241 mtu 1476 up
ip addr replace 10.100.1.226/31 dev gre241
ip link del gre242 2>/dev/null; ip tunnel add gre242 mode gre local 198.18.5.2 remote 198.18.37.2 ttl 64
ip link set dev gre242 mtu 1476 up
ip addr replace 10.100.1.228/31 dev gre242
ip link del gre245 2>/dev/null; ip tunnel add gre245 mode gre local 198.18.5.2 remote 198.18.38.2 ttl 64
ip link set dev gre245 mtu 1476 up
ip addr replace 10.100.1.234/31 dev gre245
ip link del gre246 2>/dev/null; ip tunnel add gre246 mode gre local 198.18.5.2 remote 198.18.39.2 ttl 64
ip link set dev gre246 mtu 1476 up
ip addr replace 10.100.1.236/31 dev gre246
ip link del gre249 2>/dev/null; ip tunnel add gre249 mode gre local 198.18.5.2 remote 198.18.40.2 ttl 64
ip link set dev gre249 mtu 1476 up
ip addr replace 10.100.1.242/31 dev gre249
ip link del gre250 2>/dev/null; ip tunnel add gre250 mode gre local 198.18.5.2 remote 198.18.41.2 ttl 64
ip link set dev gre250 mtu 1476 up
ip addr replace 10.100.1.244/31 dev gre250
ip link del gre253 2>/dev/null; ip tunnel add gre253 mode gre local 198.18.5.2 remote 198.18.42.2 ttl 64
ip link set dev gre253 mtu 1476 up
ip addr replace 10.100.1.250/31 dev gre253
ip link del gre255 2>/dev/null; ip tunnel add gre255 mode gre local 198.18.5.2 remote 198.18.43.2 ttl 64
ip link set dev gre255 mtu 1476 up
ip addr replace 10.100.1.254/31 dev gre255
ip link del gre256 2>/dev/null; ip tunnel add gre256 mode gre local 198.18.5.2 remote 198.18.44.2 ttl 64
ip link set dev gre256 mtu 1476 up
ip addr replace 10.100.2.0/31 dev gre256
ip link del gre259 2>/dev/null; ip tunnel add gre259 mode gre local 198.18.5.2 remote 198.18.45.2 ttl 64
ip link set dev gre259 mtu 1476 up
ip addr replace 10.100.2.6/31 dev gre259
ip link del gre260 2>/dev/null; ip tunnel add gre260 mode gre local 198.18.5.2 remote 198.18.46.2 ttl 64
ip link set dev gre260 mtu 1476 up
ip addr replace 10.100.2.8/31 dev gre260
ip link del gre263 2>/dev/null; ip tunnel add gre263 mode gre local 198.18.5.2 remote 198.18.47.2 ttl 64
ip link set dev gre263 mtu 1476 up
ip addr replace 10.100.2.14/31 dev gre263
ip link del gre264 2>/dev/null; ip tunnel add gre264 mode gre local 198.18.5.2 remote 198.18.48.2 ttl 64
ip link set dev gre264 mtu 1476 up
ip addr replace 10.100.2.16/31 dev gre264
ip link del gre267 2>/dev/null; ip tunnel add gre267 mode gre local 198.18.5.2 remote 198.18.49.2 ttl 64
ip link set dev gre267 mtu 1476 up
ip addr replace 10.100.2.22/31 dev gre267
pkill -x keepalived; sleep 0.2
echo backup > /run/gwos/ha_state
sh /etc/gwos/ha-apply.sh
keepalived -f /etc/gwos/keepalived.conf -p /run/gwos/keepalived.pid -r /run/gwos/vrrp.pid --log-facility=3
pkill -x softflowd; sleep 0.2
softflowd -i 1:eth1 -n 192.168.250.1:2055 -v 5 -s 100 -t maxlife=15 -t expint=5 -t tcp=10 -t udp=10 -t icmp=10 -t general=10 -t tcp.fin=5 -t tcp.rst=5 -p /run/softflowd.eth1.pid -c /run/softflowd.eth1.ctl inbound
softflowd -i 2:eth2 -n 192.168.250.1:2055 -v 5 -s 100 -t maxlife=15 -t expint=5 -t tcp=10 -t udp=10 -t icmp=10 -t general=10 -t tcp.fin=5 -t tcp.rst=5 -p /run/softflowd.eth2.pid -c /run/softflowd.eth2.ctl inbound
true
