#!/bin/sh
ip rule del from 198.18.7.2 2>/dev/null; ip rule add from 198.18.7.2 table 101
ip route replace default via 198.18.7.1 dev eth2 table 101 2>/dev/null || true
ip route replace unreachable default metric 4000 table 101
ip rule del from 198.18.7.6 2>/dev/null; ip rule add from 198.18.7.6 table 102
ip route replace default via 198.18.7.5 dev eth3 table 102 2>/dev/null || true
ip route replace unreachable default metric 4000 table 102
ip route replace default via 198.18.7.1 dev eth2 2>/dev/null || true
true
