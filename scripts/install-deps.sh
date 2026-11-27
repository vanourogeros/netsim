#!/usr/bin/env bash
# Host dependencies for the emulation oracle N: docker + containerlab.
# Everything else (FRR, softflowd, iperf3, fping) lives in the node image.
set -euo pipefail

if ! command -v docker >/dev/null; then
  sudo apt-get update -qq
  sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq docker.io
fi
sudo systemctl enable --now docker >/dev/null

if ! command -v containerlab >/dev/null; then
  curl -sL https://containerlab.dev/setup | sudo -E bash -s "install-containerlab"
fi

sudo docker version --format 'docker {{.Server.Version}}'
containerlab version | grep -i version
