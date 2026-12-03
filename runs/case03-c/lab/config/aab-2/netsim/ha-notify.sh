#!/bin/sh
echo "$1" > /run/netsim/ha_state
logger -t ha "VRRP instance LAN: this node is now $1"
sh /etc/netsim/ha-apply.sh
