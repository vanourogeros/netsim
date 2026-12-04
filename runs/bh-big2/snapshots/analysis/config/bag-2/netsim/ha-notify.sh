#!/bin/sh
echo "$1" > /run/gwos/ha_state
logger -t ha "VRRP instance LAN: this node is now $1"
sh /etc/gwos/ha-apply.sh
