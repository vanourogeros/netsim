#!/bin/sh
# boot script for bb09 (generated)
mkdir -p /run/gwos
for i in eth1 eth2 eth3 eth4 eth5 eth6 eth7 eth8 eth9 eth10 eth11 eth12 eth13; do
  n=0; while [ ! -e /sys/class/net/$i ] && [ $n -lt 300 ]; do sleep 0.2; n=$((n+1)); done
  ethtool -K $i tso off gso off gro off >/dev/null 2>&1
  tc qdisc replace dev $i root netem delay 1ms rate 100mbit limit 200
done
ip link set dev eth1 mtu 9100
ip link set dev eth2 mtu 9100
ip link set dev eth3 mtu 9100
ip link set dev eth4 mtu 9100
ip link set dev eth5 mtu 9100
ip link set dev eth6 mtu 9100
ip link set dev eth7 mtu 9100
ip link set dev eth8 mtu 9100
ip link set dev eth9 mtu 9100
ip link set dev eth10 mtu 1600
ip link set dev eth11 mtu 1600
ip link set dev eth12 mtu 1600
ip link set dev eth13 mtu 1600
sysctl -qw net.ipv4.ip_forward=1 net.ipv4.conf.all.rp_filter=0 net.ipv4.conf.default.rp_filter=0 net.mpls.platform_labels=1048575 net.ipv4.tcp_l3mdev_accept=1 2>/dev/null
sysctl -qw net.ipv4.tcp_mtu_probing=2 net.ipv4.tcp_base_mss=1200
sysctl -qw net.mpls.conf.lo.input=1
sysctl -qw net.mpls.conf.eth1.input=1
sysctl -qw net.mpls.conf.eth2.input=1
sysctl -qw net.mpls.conf.eth3.input=1
sysctl -qw net.mpls.conf.eth4.input=1
sysctl -qw net.mpls.conf.eth5.input=1
sysctl -qw net.mpls.conf.eth6.input=1
sysctl -qw net.mpls.conf.eth7.input=1
sysctl -qw net.mpls.conf.eth8.input=1
sysctl -qw net.mpls.conf.eth9.input=1
sysctl -qw net.mpls.conf.eth10.input=1
sysctl -qw net.mpls.conf.eth11.input=1
sysctl -qw net.mpls.conf.eth12.input=1
sysctl -qw net.mpls.conf.eth13.input=1
pkill -x softflowd; sleep 0.2
softflowd -i 1:eth1 -n 192.168.250.1:2055 -v 5 -s 100 -t maxlife=15 -t expint=5 -t tcp=10 -t udp=10 -t icmp=10 -t general=10 -t tcp.fin=5 -t tcp.rst=5 -p /run/softflowd.eth1.pid -c /run/softflowd.eth1.ctl inbound
softflowd -i 2:eth2 -n 192.168.250.1:2055 -v 5 -s 100 -t maxlife=15 -t expint=5 -t tcp=10 -t udp=10 -t icmp=10 -t general=10 -t tcp.fin=5 -t tcp.rst=5 -p /run/softflowd.eth2.pid -c /run/softflowd.eth2.ctl inbound
softflowd -i 3:eth3 -n 192.168.250.1:2055 -v 5 -s 100 -t maxlife=15 -t expint=5 -t tcp=10 -t udp=10 -t icmp=10 -t general=10 -t tcp.fin=5 -t tcp.rst=5 -p /run/softflowd.eth3.pid -c /run/softflowd.eth3.ctl inbound
softflowd -i 4:eth4 -n 192.168.250.1:2055 -v 5 -s 100 -t maxlife=15 -t expint=5 -t tcp=10 -t udp=10 -t icmp=10 -t general=10 -t tcp.fin=5 -t tcp.rst=5 -p /run/softflowd.eth4.pid -c /run/softflowd.eth4.ctl inbound
softflowd -i 5:eth5 -n 192.168.250.1:2055 -v 5 -s 100 -t maxlife=15 -t expint=5 -t tcp=10 -t udp=10 -t icmp=10 -t general=10 -t tcp.fin=5 -t tcp.rst=5 -p /run/softflowd.eth5.pid -c /run/softflowd.eth5.ctl inbound
softflowd -i 6:eth6 -n 192.168.250.1:2055 -v 5 -s 100 -t maxlife=15 -t expint=5 -t tcp=10 -t udp=10 -t icmp=10 -t general=10 -t tcp.fin=5 -t tcp.rst=5 -p /run/softflowd.eth6.pid -c /run/softflowd.eth6.ctl inbound
softflowd -i 7:eth7 -n 192.168.250.1:2055 -v 5 -s 100 -t maxlife=15 -t expint=5 -t tcp=10 -t udp=10 -t icmp=10 -t general=10 -t tcp.fin=5 -t tcp.rst=5 -p /run/softflowd.eth7.pid -c /run/softflowd.eth7.ctl inbound
softflowd -i 8:eth8 -n 192.168.250.1:2055 -v 5 -s 100 -t maxlife=15 -t expint=5 -t tcp=10 -t udp=10 -t icmp=10 -t general=10 -t tcp.fin=5 -t tcp.rst=5 -p /run/softflowd.eth8.pid -c /run/softflowd.eth8.ctl inbound
softflowd -i 9:eth9 -n 192.168.250.1:2055 -v 5 -s 100 -t maxlife=15 -t expint=5 -t tcp=10 -t udp=10 -t icmp=10 -t general=10 -t tcp.fin=5 -t tcp.rst=5 -p /run/softflowd.eth9.pid -c /run/softflowd.eth9.ctl inbound
softflowd -i 10:eth10 -n 192.168.250.1:2055 -v 5 -s 100 -t maxlife=15 -t expint=5 -t tcp=10 -t udp=10 -t icmp=10 -t general=10 -t tcp.fin=5 -t tcp.rst=5 -p /run/softflowd.eth10.pid -c /run/softflowd.eth10.ctl inbound
softflowd -i 11:eth11 -n 192.168.250.1:2055 -v 5 -s 100 -t maxlife=15 -t expint=5 -t tcp=10 -t udp=10 -t icmp=10 -t general=10 -t tcp.fin=5 -t tcp.rst=5 -p /run/softflowd.eth11.pid -c /run/softflowd.eth11.ctl inbound
softflowd -i 12:eth12 -n 192.168.250.1:2055 -v 5 -s 100 -t maxlife=15 -t expint=5 -t tcp=10 -t udp=10 -t icmp=10 -t general=10 -t tcp.fin=5 -t tcp.rst=5 -p /run/softflowd.eth12.pid -c /run/softflowd.eth12.ctl inbound
softflowd -i 13:eth13 -n 192.168.250.1:2055 -v 5 -s 100 -t maxlife=15 -t expint=5 -t tcp=10 -t udp=10 -t icmp=10 -t general=10 -t tcp.fin=5 -t tcp.rst=5 -p /run/softflowd.eth13.pid -c /run/softflowd.eth13.ctl inbound
true
