#!/bin/sh
st=$(cat /run/gwos/ha_state 2>/dev/null)
case "$st" in master|standalone) c="no ip ospf passive" ;; *) c="ip ospf passive" ;; esac
for n in 1 2 3 4 5; do vtysh -c 'conf t' -c 'interface gre45' -c "$c" -c 'interface gre47' -c "$c" -c 'interface gre129' -c "$c" -c 'interface gre131' -c "$c" -c 'interface gre213' -c "$c" -c 'interface gre215' -c "$c" >/dev/null 2>&1 && break; sleep 1; done
