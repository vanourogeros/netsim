#!/bin/sh
st=$(cat /run/gwos/ha_state 2>/dev/null)
case "$st" in master|standalone) c="no ip ospf passive" ;; *) c="ip ospf passive" ;; esac
for n in 1 2 3 4 5; do vtysh -c 'conf t' -c 'interface gre92' -c "$c" -c 'interface gre94' -c "$c" -c 'interface gre176' -c "$c" -c 'interface gre178' -c "$c" -c 'interface gre260' -c "$c" -c 'interface gre262' -c "$c" >/dev/null 2>&1 && break; sleep 1; done
