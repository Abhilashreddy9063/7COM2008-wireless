#!/bin/bash
# Run on the VM (normal terminal) after Task 3 if web browsing on the VM stops working.
if [ -f /tmp/resolv.conf.backup ]; then sudo cp /tmp/resolv.conf.backup /etc/resolv.conf; fi
sudo systemctl restart systemd-resolved 2>/dev/null; echo "DNS restored."
