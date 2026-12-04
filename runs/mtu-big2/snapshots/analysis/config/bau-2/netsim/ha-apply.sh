#!/bin/sh
st=$(cat /run/gwos/ha_state 2>/dev/null)
case "$st" in master|standalone) c="no ip ospf passive" ;; *) c="ip ospf passive" ;; esac
for n in 1 2 3 4 5; do vtysh -c 'conf t' -c 'interface gre88' -c "$c" -c 'interface gre90' -c "$c" -c 'interface gre172' -c "$c" -c 'interface gre174' -c "$c" -c 'interface gre256' -c "$c" -c 'interface gre258' -c "$c" >/dev/null 2>&1 && break; sleep 1; done
