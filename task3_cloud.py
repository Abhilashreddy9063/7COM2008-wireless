#!/usr/bin/env python3
"""
7COM2008 Wireless, Mobile and Cloud Networking - Coursework TASK 3
Student ID : 25113266

Cloud-service emulation (Figure 3):
    H1 ---\
           s1 ---- s2 ---- s3 ---- nat0 ---- Internet ---- render.com static site
    H2 ---/

  * 3 switches (s1, s2, s3) in a line, 2 hosts (h1, h2) on s1.
  * A Mininet NAT node (nat0) on s3 is the default gateway for the hosts and
    masquerades their 10.0.0.0/24 traffic out of the VM's internet interface.
  * H1 then views the render.com website from its xterm (curl / lynx / w3m).

Run with:   sudo python3 task3_cloud.py
"""

from mininet.net import Mininet
from mininet.node import OVSSwitch
from mininet.cli import CLI
from mininet.log import setLogLevel, info

# Change this to YOUR render.com URL after deploying the site
SITE_URL = 'https://cloudpage-25113266.onrender.com'


def cloud():
    "Build the Task 3 topology and connect it to the internet through NAT."

    # Standalone OVS switches (simple L2 learning switches, no loop in a line).
    net = Mininet(controller=None, ipBase='10.0.0.0/24', build=False)

    info('*** Adding hosts\n')
    h1 = net.addHost('h1', ip='10.0.0.1/24', mac='00:00:00:00:00:01')
    h2 = net.addHost('h2', ip='10.0.0.2/24', mac='00:00:00:00:00:02')

    info('*** Adding 3 switches\n')
    s1 = net.addSwitch('s1', cls=OVSSwitch, failMode='standalone')
    s2 = net.addSwitch('s2', cls=OVSSwitch, failMode='standalone')
    s3 = net.addSwitch('s3', cls=OVSSwitch, failMode='standalone')

    info('*** Adding links (Figure 3)\n')
    net.addLink(h1, s1)
    net.addLink(h2, s1)
    net.addLink(s1, s2)
    net.addLink(s2, s3)

    info('*** Adding NAT gateway on s3 (the path to the "cloud")\n')
    # nat0 runs in the root namespace, gets 10.0.0.254 and enables IP forwarding
    # plus an iptables MASQUERADE rule on the VM's default (internet) interface.
    nat = net.addNAT(name='nat0', connect=s3, ip='10.0.0.254/24')
    nat.configDefault()

    info('*** Starting network\n')
    net.build()
    net.start()

    info('*** Setting the default route of each host to the NAT gateway\n')
    for host in (h1, h2):
        host.cmd('ip route flush root 0/0')
        host.cmd('ip route add default via 10.0.0.254')

    info('\n*** Commands to connect H1 to the internet and view the site (guidebook):\n')
    info('    xterm h1\n')
    info('      ip route                                    # default via 10.0.0.254\n')
    info('      echo "nameserver 8.8.8.8" > /etc/resolv.conf\n')
    info('      echo "nameserver 8.8.4.4" >> /etc/resolv.conf\n')
    info('      ping -c 4 8.8.8.8 ; ping -c 4 google.com\n')
    info('      curl %s\n' % SITE_URL)
    info('      lynx %s     (or: w3m %s)\n\n' % (SITE_URL, SITE_URL))

    CLI(net)

    info('*** Stopping network\n')
    net.stop()


if __name__ == '__main__':
    setLogLevel('info')
    cloud()
