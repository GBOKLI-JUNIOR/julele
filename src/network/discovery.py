import socket
import threading
import json
import time
import struct
import os

MULTICAST_GROUP = '239.255.42.99'
MULTICAST_PORT  = 6000

class NodeDiscovery:
    def __init__(self, node_id, tcp_port):
        self.node_id    = node_id
        self.tcp_port   = tcp_port
        self.peer_table = {}
        self.running    = True

    def start(self):
        t1 = threading.Thread(target=self._send_hello_loop, daemon=True)
        t2 = threading.Thread(target=self._listen_loop,     daemon=True)
        t1.start()
        t2.start()
        print('[NETWORK] Decouverte demarree')

    def _send_hello_loop(self):
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, 2)
        while self.running:
            hello = json.dumps({
                'type':      'HELLO',
                'node_id':   self.node_id,
                'tcp_port':  self.tcp_port,
                'timestamp': time.time()
            }).encode()
            sock.sendto(hello, (MULTICAST_GROUP, MULTICAST_PORT))
            print('[NETWORK] HELLO diffuse')
            time.sleep(30)

    def _listen_loop(self):
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.bind(('', MULTICAST_PORT))
        group = socket.inet_aton(MULTICAST_GROUP)
        mreq  = struct.pack('4sL', group, socket.INADDR_ANY)
        sock.setsockopt(socket.IPPROTO_IP, socket.IP_ADD_MEMBERSHIP, mreq)
        while self.running:
            try:
                data, addr = sock.recvfrom(1024)
                pkt = json.loads(data.decode())
                if pkt['type'] == 'HELLO' and pkt['node_id'] != self.node_id:
                    self.peer_table[pkt['node_id']] = {
                        'ip':        addr[0],
                        'port':      pkt['tcp_port'],
                        'last_seen': time.time()
                    }
                    print('[NETWORK] Pair decouvert -> ' + addr[0])
                    self._save_peers()
            except Exception as e:
                print('[NETWORK] Erreur: ' + str(e))

    def _save_peers(self):
        os.makedirs('.archipel', exist_ok=True)
        with open('.archipel/peers.json', 'w') as f:
            json.dump(self.peer_table, f, indent=2)

    def get_peers(self):
        now = time.time()
        self.peer_table = {k: v for k, v in self.peer_table.items() if now - v['last_seen'] < 90}
        return self.peer_table
