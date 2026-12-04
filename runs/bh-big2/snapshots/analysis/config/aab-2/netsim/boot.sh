#!/bin/sh
# boot script for aab-2 (generated)
mkdir -p /run/gwos
for i in eth1 eth2; do
  n=0; while [ ! -e /sys/class/net/$i ] && [ $n -lt 300 ]; do sleep 0.2; n=$((n+1)); done
  ethtool -K $i tso off gso off gro off >/dev/null 2>&1
  ip link set dev $i mtu 1500
  tc qdisc replace dev $i root netem delay 1ms rate 100mbit limit 200
done
sysctl -qw net.ipv4.igmp_max_memberships=1024 net.ipv4.ip_forward=1 net.ipv4.conf.all.rp_filter=0 net.ipv4.conf.default.rp_filter=0
ip addr replace 10.255.0.6/32 dev lo
ip addr replace 172.16.3.3/24 dev eth1
ip addr replace 198.18.6.2/30 dev eth2
ip link set dev eth2 up
sh /etc/gwos/routes.sh
ip link del gre6 2>/dev/null; ip tunnel add gre6 mode gre local 198.18.6.2 remote 198.18.1.2 ttl 64
ip link set dev gre6 mtu 1476 up
ip addr replace 10.100.0.13/31 dev gre6
ip link del gre8 2>/dev/null; ip tunnel add gre8 mode gre local 198.18.6.2 remote 198.18.2.2 ttl 64
ip link set dev gre8 mtu 1476 up
ip addr replace 10.100.0.17/31 dev gre8
ip link del gre12 2>/dev/null; ip tunnel add gre12 mode gre local 198.18.6.2 remote 198.18.3.2 ttl 64
ip link set dev gre12 mtu 1476 up
ip addr replace 10.100.0.25/31 dev gre12
ip link del gre14 2>/dev/null; ip tunnel add gre14 mode gre local 198.18.6.2 remote 198.18.4.2 ttl 64
ip link set dev gre14 mtu 1476 up
ip addr replace 10.100.0.29/31 dev gre14
ip link del gre187 2>/dev/null; ip tunnel add gre187 mode gre local 198.18.6.2 remote 198.18.8.2 ttl 64
ip link set dev gre187 mtu 1476 up
ip addr replace 10.100.1.118/31 dev gre187
ip link del gre188 2>/dev/null; ip tunnel add gre188 mode gre local 198.18.6.2 remote 198.18.9.2 ttl 64
ip link set dev gre188 mtu 1476 up
ip addr replace 10.100.1.120/31 dev gre188
ip link del gre191 2>/dev/null; ip tunnel add gre191 mode gre local 198.18.6.2 remote 198.18.10.2 ttl 64
ip link set dev gre191 mtu 1476 up
ip addr replace 10.100.1.126/31 dev gre191
ip link del gre192 2>/dev/null; ip tunnel add gre192 mode gre local 198.18.6.2 remote 198.18.11.2 ttl 64
ip link set dev gre192 mtu 1476 up
ip addr replace 10.100.1.128/31 dev gre192
ip link del gre195 2>/dev/null; ip tunnel add gre195 mode gre local 198.18.6.2 remote 198.18.12.2 ttl 64
ip link set dev gre195 mtu 1476 up
ip addr replace 10.100.1.134/31 dev gre195
ip link del gre196 2>/dev/null; ip tunnel add gre196 mode gre local 198.18.6.2 remote 198.18.13.2 ttl 64
ip link set dev gre196 mtu 1476 up
ip addr replace 10.100.1.136/31 dev gre196
ip link del gre198 2>/dev/null; ip tunnel add gre198 mode gre local 198.18.6.2 remote 198.18.14.2 ttl 64
ip link set dev gre198 mtu 1476 up
ip addr replace 10.100.1.140/31 dev gre198
ip link del gre201 2>/dev/null; ip tunnel add gre201 mode gre local 198.18.6.2 remote 198.18.15.2 ttl 64
ip link set dev gre201 mtu 1476 up
ip addr replace 10.100.1.146/31 dev gre201
ip link del gre202 2>/dev/null; ip tunnel add gre202 mode gre local 198.18.6.2 remote 198.18.16.2 ttl 64
ip link set dev gre202 mtu 1476 up
ip addr replace 10.100.1.148/31 dev gre202
ip link del gre205 2>/dev/null; ip tunnel add gre205 mode gre local 198.18.6.2 remote 198.18.17.2 ttl 64
ip link set dev gre205 mtu 1476 up
ip addr replace 10.100.1.154/31 dev gre205
ip link del gre206 2>/dev/null; ip tunnel add gre206 mode gre local 198.18.6.2 remote 198.18.18.2 ttl 64
ip link set dev gre206 mtu 1476 up
ip addr replace 10.100.1.156/31 dev gre206
ip link del gre209 2>/dev/null; ip tunnel add gre209 mode gre local 198.18.6.2 remote 198.18.19.2 ttl 64
ip link set dev gre209 mtu 1476 up
ip addr replace 10.100.1.162/31 dev gre209
ip link del gre210 2>/dev/null; ip tunnel add gre210 mode gre local 198.18.6.2 remote 198.18.20.2 ttl 64
ip link set dev gre210 mtu 1476 up
ip addr replace 10.100.1.164/31 dev gre210
ip link del gre212 2>/dev/null; ip tunnel add gre212 mode gre local 198.18.6.2 remote 198.18.21.2 ttl 64
ip link set dev gre212 mtu 1476 up
ip addr replace 10.100.1.168/31 dev gre212
ip link del gre215 2>/dev/null; ip tunnel add gre215 mode gre local 198.18.6.2 remote 198.18.22.2 ttl 64
ip link set dev gre215 mtu 1476 up
ip addr replace 10.100.1.174/31 dev gre215
ip link del gre216 2>/dev/null; ip tunnel add gre216 mode gre local 198.18.6.2 remote 198.18.23.2 ttl 64
ip link set dev gre216 mtu 1476 up
ip addr replace 10.100.1.176/31 dev gre216
ip link del gre219 2>/dev/null; ip tunnel add gre219 mode gre local 198.18.6.2 remote 198.18.24.2 ttl 64
ip link set dev gre219 mtu 1476 up
ip addr replace 10.100.1.182/31 dev gre219
ip link del gre220 2>/dev/null; ip tunnel add gre220 mode gre local 198.18.6.2 remote 198.18.25.2 ttl 64
ip link set dev gre220 mtu 1476 up
ip addr replace 10.100.1.184/31 dev gre220
ip link del gre223 2>/dev/null; ip tunnel add gre223 mode gre local 198.18.6.2 remote 198.18.26.2 ttl 64
ip link set dev gre223 mtu 1476 up
ip addr replace 10.100.1.190/31 dev gre223
ip link del gre224 2>/dev/null; ip tunnel add gre224 mode gre local 198.18.6.2 remote 198.18.27.2 ttl 64
ip link set dev gre224 mtu 1476 up
ip addr replace 10.100.1.192/31 dev gre224
ip link del gre226 2>/dev/null; ip tunnel add gre226 mode gre local 198.18.6.2 remote 198.18.28.2 ttl 64
ip link set dev gre226 mtu 1476 up
ip addr replace 10.100.1.196/31 dev gre226
ip link del gre229 2>/dev/null; ip tunnel add gre229 mode gre local 198.18.6.2 remote 198.18.29.2 ttl 64
ip link set dev gre229 mtu 1476 up
ip addr replace 10.100.1.202/31 dev gre229
ip link del gre230 2>/dev/null; ip tunnel add gre230 mode gre local 198.18.6.2 remote 198.18.30.2 ttl 64
ip link set dev gre230 mtu 1476 up
ip addr replace 10.100.1.204/31 dev gre230
ip link del gre233 2>/dev/null; ip tunnel add gre233 mode gre local 198.18.6.2 remote 198.18.31.2 ttl 64
ip link set dev gre233 mtu 1476 up
ip addr replace 10.100.1.210/31 dev gre233
ip link del gre234 2>/dev/null; ip tunnel add gre234 mode gre local 198.18.6.2 remote 198.18.32.2 ttl 64
ip link set dev gre234 mtu 1476 up
ip addr replace 10.100.1.212/31 dev gre234
ip link del gre237 2>/dev/null; ip tunnel add gre237 mode gre local 198.18.6.2 remote 198.18.33.2 ttl 64
ip link set dev gre237 mtu 1476 up
ip addr replace 10.100.1.218/31 dev gre237
ip link del gre238 2>/dev/null; ip tunnel add gre238 mode gre local 198.18.6.2 remote 198.18.34.2 ttl 64
ip link set dev gre238 mtu 1476 up
ip addr replace 10.100.1.220/31 dev gre238
ip link del gre240 2>/dev/null; ip tunnel add gre240 mode gre local 198.18.6.2 remote 198.18.35.2 ttl 64
ip link set dev gre240 mtu 1476 up
ip addr replace 10.100.1.224/31 dev gre240
ip link del gre243 2>/dev/null; ip tunnel add gre243 mode gre local 198.18.6.2 remote 198.18.36.2 ttl 64
ip link set dev gre243 mtu 1476 up
ip addr replace 10.100.1.230/31 dev gre243
ip link del gre244 2>/dev/null; ip tunnel add gre244 mode gre local 198.18.6.2 remote 198.18.37.2 ttl 64
ip link set dev gre244 mtu 1476 up
ip addr replace 10.100.1.232/31 dev gre244
ip link del gre247 2>/dev/null; ip tunnel add gre247 mode gre local 198.18.6.2 remote 198.18.38.2 ttl 64
ip link set dev gre247 mtu 1476 up
ip addr replace 10.100.1.238/31 dev gre247
ip link del gre248 2>/dev/null; ip tunnel add gre248 mode gre local 198.18.6.2 remote 198.18.39.2 ttl 64
ip link set dev gre248 mtu 1476 up
ip addr replace 10.100.1.240/31 dev gre248
ip link del gre251 2>/dev/null; ip tunnel add gre251 mode gre local 198.18.6.2 remote 198.18.40.2 ttl 64
ip link set dev gre251 mtu 1476 up
ip addr replace 10.100.1.246/31 dev gre251
ip link del gre252 2>/dev/null; ip tunnel add gre252 mode gre local 198.18.6.2 remote 198.18.41.2 ttl 64
ip link set dev gre252 mtu 1476 up
ip addr replace 10.100.1.248/31 dev gre252
ip link del gre254 2>/dev/null; ip tunnel add gre254 mode gre local 198.18.6.2 remote 198.18.42.2 ttl 64
ip link set dev gre254 mtu 1476 up
ip addr replace 10.100.1.252/31 dev gre254
ip link del gre257 2>/dev/null; ip tunnel add gre257 mode gre local 198.18.6.2 remote 198.18.43.2 ttl 64
ip link set dev gre257 mtu 1476 up
ip addr replace 10.100.2.2/31 dev gre257
ip link del gre258 2>/dev/null; ip tunnel add gre258 mode gre local 198.18.6.2 remote 198.18.44.2 ttl 64
ip link set dev gre258 mtu 1476 up
ip addr replace 10.100.2.4/31 dev gre258
ip link del gre261 2>/dev/null; ip tunnel add gre261 mode gre local 198.18.6.2 remote 198.18.45.2 ttl 64
ip link set dev gre261 mtu 1476 up
ip addr replace 10.100.2.10/31 dev gre261
ip link del gre262 2>/dev/null; ip tunnel add gre262 mode gre local 198.18.6.2 remote 198.18.46.2 ttl 64
ip link set dev gre262 mtu 1476 up
ip addr replace 10.100.2.12/31 dev gre262
ip link del gre265 2>/dev/null; ip tunnel add gre265 mode gre local 198.18.6.2 remote 198.18.47.2 ttl 64
ip link set dev gre265 mtu 1476 up
ip addr replace 10.100.2.18/31 dev gre265
ip link del gre266 2>/dev/null; ip tunnel add gre266 mode gre local 198.18.6.2 remote 198.18.48.2 ttl 64
ip link set dev gre266 mtu 1476 up
ip addr replace 10.100.2.20/31 dev gre266
ip link del gre268 2>/dev/null; ip tunnel add gre268 mode gre local 198.18.6.2 remote 198.18.49.2 ttl 64
ip link set dev gre268 mtu 1476 up
ip addr replace 10.100.2.24/31 dev gre268
pkill -x keepalived; sleep 0.2
echo backup > /run/gwos/ha_state
sh /etc/gwos/ha-apply.sh
keepalived -f /etc/gwos/keepalived.conf -p /run/gwos/keepalived.pid -r /run/gwos/vrrp.pid --log-facility=3
pkill -x softflowd; sleep 0.2
softflowd -i 1:eth1 -n 192.168.250.1:2055 -v 5 -s 100 -t maxlife=15 -t expint=5 -t tcp=10 -t udp=10 -t icmp=10 -t general=10 -t tcp.fin=5 -t tcp.rst=5 -p /run/softflowd.eth1.pid -c /run/softflowd.eth1.ctl inbound
softflowd -i 2:eth2 -n 192.168.250.1:2055 -v 5 -s 100 -t maxlife=15 -t expint=5 -t tcp=10 -t udp=10 -t icmp=10 -t general=10 -t tcp.fin=5 -t tcp.rst=5 -p /run/softflowd.eth2.pid -c /run/softflowd.eth2.ctl inbound
true
