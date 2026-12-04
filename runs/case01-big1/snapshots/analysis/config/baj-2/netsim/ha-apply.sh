#!/bin/sh
st=$(cat /run/gwos/ha_state 2>/dev/null)
case "$st" in master|standalone) c="no ip ospf passive" ;; *) c="ip ospf passive" ;; esac
for n in 1 2 3 4 5; do vtysh -c 'conf t' -c 'interface gre50' -c "$c" -c 'interface gre52' -c "$c" -c 'interface gre134' -c "$c" -c 'interface gre136' -c "$c" -c 'interface gre218' -c "$c" -c 'interface gre220' -c "$c" >/dev/null 2>&1 && break; sleep 1; done
