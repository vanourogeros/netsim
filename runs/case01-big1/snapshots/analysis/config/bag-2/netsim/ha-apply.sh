#!/bin/sh
st=$(cat /run/gwos/ha_state 2>/dev/null)
case "$st" in master|standalone) c="no ip ospf passive" ;; *) c="ip ospf passive" ;; esac
for n in 1 2 3 4 5; do vtysh -c 'conf t' -c 'interface gre40' -c "$c" -c 'interface gre42' -c "$c" -c 'interface gre124' -c "$c" -c 'interface gre126' -c "$c" -c 'interface gre208' -c "$c" -c 'interface gre210' -c "$c" >/dev/null 2>&1 && break; sleep 1; done
