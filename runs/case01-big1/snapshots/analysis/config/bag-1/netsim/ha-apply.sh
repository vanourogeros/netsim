#!/bin/sh
st=$(cat /run/gwos/ha_state 2>/dev/null)
case "$st" in master|standalone) c="no ip ospf passive" ;; *) c="ip ospf passive" ;; esac
for n in 1 2 3 4 5; do vtysh -c 'conf t' -c 'interface gre39' -c "$c" -c 'interface gre41' -c "$c" -c 'interface gre123' -c "$c" -c 'interface gre125' -c "$c" -c 'interface gre207' -c "$c" -c 'interface gre209' -c "$c" >/dev/null 2>&1 && break; sleep 1; done
