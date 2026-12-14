#!/bin/bash
# OPTIONAL: gives the ONOS GUI friendly names (Room A switch, H5 Room E, Server 1 ...)
# and suggested positions. Run AFTER ONOS is up and task2_onos_ring.py is running.
# Default ONOS REST credentials are onos / rocks.
curl -s -u onos:rocks -X POST -H "Content-Type: application/json" \
     http://localhost:8181/onos/v1/network/configuration \
     -d @"$(dirname "$0")/onos-netcfg.json" && echo "Network config pushed to ONOS."
