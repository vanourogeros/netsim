#!/bin/sh
st=$(cat /run/netsim/ha_state 2>/dev/null)
case "$st" in master|standalone) c="no ip ospf passive" ;; *) c="ip ospf passive" ;; esac
for n in 1 2 3 4 5; do vtysh -c 'conf t' -c 'interface gre5' -c "$c" -c 'interface gre7' -c "$c" -c 'interface gre11' -c "$c" -c 'interface gre13' -c "$c" >/dev/null 2>&1 && break; sleep 1; done
