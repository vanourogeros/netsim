# One image for every lab node (routers, gateways, hosts, ISP): FRR + exporters + traffic tools.
FROM quay.io/frrouting/frr:10.5.0
RUN apk add --no-cache softflowd iperf3 fping ethtool tcpdump keepalived
COPY node-start netsim-poll netsim-power /usr/local/bin/
RUN chmod +x /usr/local/bin/node-start /usr/local/bin/netsim-poll /usr/local/bin/netsim-power
CMD ["/usr/local/bin/node-start"]
