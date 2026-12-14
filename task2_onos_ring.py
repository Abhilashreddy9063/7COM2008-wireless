#!/usr/bin/env python3
"""
7COM2008 Wireless, Mobile and Cloud Networking - Coursework TASK 2
Student ID : 25113266
Assigned TCP pair : client H5 (Lecture Room E)  ->  server Server 1 (Server Room)
Assigned TCP port : 1156

Campus network for the old building (Lecture Rooms A-D), the new building
(Lecture Rooms E-F) and the Server Room, controlled by ONOS.

  * 7 OpenFlow 1.3 switches: one per lecture room (s1-s6) + one in the server room (s7)
  * RING topology:  s1(A)-s2(B)-s3(C)-s4(D)-s7(Server Room)-s6(F)-s5(E)-s1(A)
  * 6 PCs (h1-h6) and 2 servers, all in the Class B network 172.16.0.0/16
  * ONOS is used as a REMOTE controller (127.0.0.1:6653)

Start ONOS first (cd $ONOS_ROOT ; bazel build onos ; runsdn), activate
org.onosproject.openflow, org.onosproject.fwd and org.onosproject.proxyarp,
then run:   sudo python3 task2_onos_ring.py
"""

from mininet.net import Mininet
from mininet.node import RemoteController, OVSSwitch
from mininet.link import TCLink
from mininet.cli import CLI
from mininet.log import setLogLevel, info

ONOS_IP = '127.0.0.1'
ONOS_PORT = 6653
TCP_PORT = 1156


def campus():
    "Build the ring campus network and hand control to ONOS."

    net = Mininet(controller=None, switch=OVSSwitch, link=TCLink,
                  autoSetMacs=False, build=False)

    info('*** Adding the ONOS remote controller\n')
    c0 = net.addController('c0', controller=RemoteController,
                           ip=ONOS_IP, port=ONOS_PORT)

    info('*** Adding switches (fixed DPIDs so ONOS device IDs are predictable)\n')
    # dpid 1..7  ->  ONOS device of:0000000000000001 ... of:0000000000000007
    s1 = net.addSwitch('s1', dpid='0000000000000001', protocols='OpenFlow13')  # Lecture Room A (old building)
    s2 = net.addSwitch('s2', dpid='0000000000000002', protocols='OpenFlow13')  # Lecture Room B (old building)
    s3 = net.addSwitch('s3', dpid='0000000000000003', protocols='OpenFlow13')  # Lecture Room C (old building)
    s4 = net.addSwitch('s4', dpid='0000000000000004', protocols='OpenFlow13')  # Lecture Room D (old building)
    s5 = net.addSwitch('s5', dpid='0000000000000005', protocols='OpenFlow13')  # Lecture Room E (new building)
    s6 = net.addSwitch('s6', dpid='0000000000000006', protocols='OpenFlow13')  # Lecture Room F (new building)
    s7 = net.addSwitch('s7', dpid='0000000000000007', protocols='OpenFlow13')  # Server Room

    info('*** Adding hosts and servers (Table 3, Class B /16)\n')
    h1 = net.addHost('h1', ip='172.16.1.10/16', mac='00:00:00:00:00:01')  # Lecture Room A
    h2 = net.addHost('h2', ip='172.16.2.10/16', mac='00:00:00:00:00:02')  # Lecture Room B
    h3 = net.addHost('h3', ip='172.16.3.10/16', mac='00:00:00:00:00:03')  # Lecture Room C
    h4 = net.addHost('h4', ip='172.16.4.10/16', mac='00:00:00:00:00:04')  # Lecture Room D
    h5 = net.addHost('h5', ip='172.16.5.10/16', mac='00:00:00:00:00:05')  # Lecture Room E
    h6 = net.addHost('h6', ip='172.16.6.10/16', mac='00:00:00:00:00:06')  # Lecture Room F
    server1 = net.addHost('server1', ip='172.16.100.1/16', mac='00:00:00:00:01:01')  # Server Room
    server2 = net.addHost('server2', ip='172.16.100.2/16', mac='00:00:00:00:01:02')  # Server Room

    info('*** Access links: each PC to its room switch, both servers to s7\n')
    for host, switch in ((h1, s1), (h2, s2), (h3, s3), (h4, s4),
                         (h5, s5), (h6, s6), (server1, s7), (server2, s7)):
        net.addLink(host, switch, bw=100)

    info('*** Ring backbone links (old building -> server room -> new building -> back)\n')
    ring = [(s1, s2), (s2, s3), (s3, s4),   # inside the old building
            (s4, s7),                        # old building  <-> server room
            (s7, s6),                        # server room   <-> new building
            (s6, s5),                        # inside the new building
            (s5, s1)]                        # new building  <-> old building (closes the ring)
    for a, b in ring:
        net.addLink(a, b, bw=100)

    info('*** Starting network\n')
    net.build()
    c0.start()
    for sw in (s1, s2, s3, s4, s5, s6, s7):
        sw.start([c0])

    info('\n*** Useful commands (see the guidebook):\n')
    info('    pingall\n')
    info('    xterm server1 h5\n')
    info('      server1: iperf -s -p %d -i 1\n' % TCP_PORT)
    info('      h5     : iperf -c 172.16.100.1 -p %d -t 120 -i 1\n\n' % TCP_PORT)

    CLI(net)

    info('*** Stopping network\n')
    net.stop()


if __name__ == '__main__':
    setLogLevel('info')
    campus()
