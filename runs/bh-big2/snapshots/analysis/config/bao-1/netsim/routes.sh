#!/bin/sh
ip rule del from 198.18.33.2 2>/dev/null; ip rule add from 198.18.33.2 table 101
ip route replace default via 198.18.33.1 dev eth2 table 101 2>/dev/null || true
ip route replace unreachable default metric 4000 table 101
ip route replace default via 198.18.33.1 dev eth2 2>/dev/null || true
true
