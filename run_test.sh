#!/bin/bash
set -eo pipefail

export PYTHONDONTWRITEBYTECODE=1
export PYTHONUNBUFFERED=1
export CI=true

cd /workspace/scapy

python -m scapy.tools.UTscapy \
    -c ./test/configs/linux.utsc \
    -N \
    -b \
    -K tcpdump \
    -K wireshark \
    -K tshark \
    -K ci_only \
    -K vcan_socket \
    -K automotive_comm \
    -K imports \
    -K scanner \
    -K icmp_firewall \
    -K libpcap \
    -K samba \
    -K netaccess

