#!/bin/sh
ip route replace 172.16.0.0/12 via 172.20.18.1 dev eth1 metric 10
true
