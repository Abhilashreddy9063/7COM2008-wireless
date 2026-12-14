#!/usr/bin/env python3
"""
7COM2008 Wireless, Mobile and Cloud Networking - Coursework TASK 1
Student ID : 25113266
Assigned UDP port : 5612

Mininet-WiFi emulation of the Figure 1 floor plan:
  * 2 access points (AP1, AP2) - model DI524, WPA2, password = student ID,
    failMode = standalone, joined by ONE wired link (linear topology).
  * 2 stations (STA1, UDP) on a Class C private network 192.168.10.0/24.
  * STA1 moves from AP1's coverage area to AP2's coverage area
    between t = 10 s and t = 20 s (min_v = 1, max_v = 5).

Run with:   sudo python3 task1_wifi.py
"""

from mininet.log import setLogLevel, info
from mn_wifi.net import Mininet_wifi
from mn_wifi.cli import CLI

STUDENT_ID = '25113266'   # used as the WPA2 passphrase (8 characters, valid for WPA2-PSK)
UDP_PORT = 5612           # individually assigned port (Traffic Configuration list)


def topology():
    "Create and run the Task 1 Wi-Fi network."

    # No controller is added: both APs run with failMode='standalone',
    # so Open vSwitch inside each AP behaves as a normal learning switch.
    net = Mininet_wifi()

    info('*** Creating access points (Table 1)\n')
    # AP1 covers the left part of the floor plan, AP2 the right part.
    # Channels 1 and 6 are non-overlapping 2.4 GHz channels -> no co-channel interference.
    ap1 = net.addAccessPoint('ap1', mac='00:00:00:00:01:00',
                             ssid='AP1-25113266', mode='g', channel='1',
                             model='DI524', range=30,
                             passwd=STUDENT_ID, encrypt='wpa2',
                             failMode='standalone', position='30,50,0')
    ap2 = net.addAccessPoint('ap2', mac='00:00:00:00:02:00',
                             ssid='AP2-25113266', mode='g', channel='6',
                             model='DI524', range=30,
                             passwd=STUDENT_ID, encrypt='wpa2',
                             failMode='standalone', position='70,50,0')

    info('*** Creating stations (Class C private addresses, Table 1)\n')
    # STA1: hand-held device that roams from AP1 to AP2 (speed limits from Table 2).
    sta1 = net.addStation('sta1', mac='00:00:00:00:00:11',
                          ip='192.168.10.1/24',
                          passwd=STUDENT_ID, encrypt='wpa2',
                          min_v=1, max_v=5,
                          position='25,50,0')
    # UDP: laptop that runs the iperf UDP server; it stays inside AP2's cell.
    udp = net.addStation('UDP', mac='00:00:00:00:00:12',
                         ip='192.168.10.2/24',
                         passwd=STUDENT_ID, encrypt='wpa2',
                         position='75,40,0')

    info('*** Configuring Wi-Fi nodes\n')
    net.configureWifiNodes()

    info('*** Creating the wired backbone link AP1 <-> AP2 (linear topology)\n')
    net.addLink(ap1, ap2)

    info('*** Drawing the Mininet-WiFi GUI plot\n')
    net.plotGraph(max_x=100, max_y=100)

    info('*** Mobility (Table 2): STA1 moves 25,50 -> 75,50 between 10 s and 20 s\n')
    # 50 m in 10 s = 5 m/s, which respects max_v = 5.
    net.startMobility(time=0)
    net.mobility(sta1, 'start', time=10, position='25.0,50.0,0.0')
    net.mobility(sta1, 'stop', time=20, position='75.0,50.0,0.0')
    net.stopMobility(time=21)

    info('*** Building and starting the network\n')
    net.build()
    ap1.start([])   # empty controller list -> standalone mode
    ap2.start([])

    info('\n*** Useful commands (see the guidebook):\n')
    info('    sta1 iw dev sta1-wlan0 link          # AP that STA1 is associated with\n')
    info('    sta1 ping -c 10 192.168.10.2         # STA1 -> UDP\n')
    info('    UDP ping -c 10 192.168.10.1          # UDP  -> STA1\n')
    info('    xterm UDP sta1\n')
    info('      UDP : iperf -s -u -p %d -i 1\n' % UDP_PORT)
    info('      sta1: iperf -c 192.168.10.2 -u -p %d -b 10M -t 120 -i 1\n\n' % UDP_PORT)

    CLI(net)

    info('*** Stopping network\n')
    net.stop()


if __name__ == '__main__':
    setLogLevel('info')
    topology()
