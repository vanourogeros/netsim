#!/bin/sh
st=$(cat /run/gwos/ha_state 2>/dev/null)
case "$st" in master|standalone) c="no ip ospf passive" ;; *) c="ip ospf passive" ;; esac
for n in 1 2 3 4 5; do vtysh -c 'conf t' -c 'interface gre82' -c "$c" -c 'interface gre84' -c "$c" -c 'interface gre166' -c "$c" -c 'interface gre168' -c "$c" -c 'interface gre250' -c "$c" -c 'interface gre252' -c "$c" >/dev/null 2>&1 && break; sleep 1; done
