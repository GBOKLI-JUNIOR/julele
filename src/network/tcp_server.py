import socket
import threading
import json

class TCPServer:
    def __init__(self, port=7777, on_message=None):
        self.port       = port
        self.on_message = on_message
        self.running    = True

    def start(self):
        server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind(('0.0.0.0', self.port))
        server.listen(10)
        print('[TCP] Serveur en ecoute sur port ' + str(self.port))
        while self.running:
            try:
                conn, addr = server.accept()
                t = threading.Thread(
                    target=self._handle_client,
                    args=(conn, addr),
                    daemon=True
                )
                t.start()
            except Exception as e:
                print('[TCP] Erreur: ' + str(e))

    def _handle_client(self, conn, addr):
        print('[TCP] Connexion de ' + addr[0])
        while True:
            try:
                data = conn.recv(65536)
                if not data:
                    break
                if self.on_message:
                    self.on_message(data, addr, conn)
                else:
                    try:
                        pkt = json.loads(data.decode())
                        if pkt.get('type') == 'MSG':
                            print('[MSG] Message chiffre recu de ' + addr[0])
                        else:
                            print('[TCP] Paquet recu de ' + addr[0])
                    except:
                        print('[TCP] Donnees brutes reçues de ' + addr[0])
            except:
                break
        conn.close()
        print('[TCP] Connexion fermee : ' + addr[0])

def send_tcp(ip, port, data):
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.connect((ip, port))
        sock.sendall(json.dumps(data).encode())
        sock.close()
        print('[TCP] Envoye a ' + ip + ':' + str(port))
        return True
    except Exception as e:
        print('[TCP] Echec envoi: ' + str(e))
        return False