#!/bin/sh
st=$(cat /run/gwos/ha_state 2>/dev/null)
case "$st" in master|standalone) c="no ip ospf passive" ;; *) c="ip ospf passive" ;; esac
for n in 1 2 3 4 5; do vtysh -c 'conf t' -c 'interface gre46' -c "$c" -c 'interface gre48' -c "$c" -c 'interface gre130' -c "$c" -c 'interface gre132' -c "$c" -c 'interface gre214' -c "$c" -c 'interface gre216' -c "$c" >/dev/null 2>&1 && break; sleep 1; done
