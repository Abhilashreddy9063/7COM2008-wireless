#!/bin/bash
# Run INSIDE the H1 xterm (Mininet: xterm h1), then:  bash h1_commands.sh <your-render-url>
URL=${1:-https://cloudpage-25113266.onrender.com}
echo "== H1 routing table (default route should be via the NAT 10.0.0.254)"; ip route
echo "== Setting public DNS servers"
cp -n /etc/resolv.conf /tmp/resolv.conf.backup 2>/dev/null
echo "nameserver 8.8.8.8" > /etc/resolv.conf
echo "nameserver 8.8.4.4" >> /etc/resolv.conf
echo "== Internet test"; ping -c 3 8.8.8.8; ping -c 3 google.com
echo "== Fetching $URL with curl"; curl -s "$URL" | head -30
echo "== Now view it in a text browser:  lynx $URL   (or  w3m $URL)"
