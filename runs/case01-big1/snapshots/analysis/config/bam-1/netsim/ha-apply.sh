#!/bin/sh
st=$(cat /run/gwos/ha_state 2>/dev/null)
case "$st" in master|standalone) c="no ip ospf passive" ;; *) c="ip ospf passive" ;; esac
for n in 1 2 3 4 5; do vtysh -c 'conf t' -c 'interface gre59' -c "$c" -c 'interface gre61' -c "$c" -c 'interface gre143' -c "$c" -c 'interface gre145' -c "$c" -c 'interface gre227' -c "$c" -c 'interface gre229' -c "$c" >/dev/null 2>&1 && break; sleep 1; done
