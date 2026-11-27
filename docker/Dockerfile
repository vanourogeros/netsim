# One image for every lab node (spine, leaf, host): FRR + exporters + traffic tools.
FROM quay.io/frrouting/frr:10.5.0
RUN apk add --no-cache softflowd iperf3 fping ethtool tcpdump
COPY node-start /usr/local/bin/node-start
RUN chmod +x /usr/local/bin/node-start
CMD ["/usr/local/bin/node-start"]
