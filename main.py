import sys
import threading
import time
import json
import os

def load_or_create_keys():
    from src.crypto.keys import load_keys
    return load_keys()

def main():
    if len(sys.argv) < 2:
        print('Usage: python main.py <commande>')
        print('  start --port 7777        Demarrer le noeud')
        print('  peers                    Lister les pairs')
        print('  status                   Etat du noeud')
        print('  msg <id> <texte>         Envoyer un message chiffre')
        print('  send <fichier>           Envoyer un fichier')
        print('  trust <node_id>          Approuver un pair')
        print('  trusted                  Voir les pairs de confiance')
        print('  test                     Tester le projet')
        return

    cmd     = sys.argv[1]
    keys    = load_or_create_keys()
    node_id = keys['verify_key']

    if cmd == 'start':
        port = 7777
        if '--port' in sys.argv:
            port = int(sys.argv[sys.argv.index('--port') + 1])

        from src.network.discovery import NodeDiscovery
        from src.network.tcp_server import TCPServer
        from src.crypto.handshake  import Handshake

        discovery = NodeDiscovery(node_id, port)
        server    = TCPServer(port=port)
        handshake = Handshake(keys)

        threading.Thread(target=discovery.start, daemon=True).start()
        threading.Thread(target=server.start,    daemon=True).start()

        print('=== ARCHIPEL DEMARRE ===')
        print('Node ID : ' + node_id[:25] + '...')
        print('Port    : ' + str(port))
        print('Ctrl+C pour arreter')
        print('========================')

        try:
            while True:
                peers = discovery.get_peers()
                print('[RESEAU] ' + str(len(peers)) + ' pair(s) connecte(s)')
                time.sleep(15)
        except KeyboardInterrupt:
            print('Noeud arrete.')

    elif cmd == 'peers':
        try:
            with open('.archipel/peers.json') as f:
                peers = json.load(f)
            if not peers:
                print('Aucun pair connu.')
                return
            print('NODE ID                    IP               PORT')
            print('-' * 55)
            for pid, info in peers.items():
                print(pid[:25] + '  ' + info['ip'] + '  ' + str(info['port']))
        except:
            print('Aucun pair. Lance le noeud dabord.')

    elif cmd == 'status':
        print('Node ID : ' + node_id[:25] + '...')
        print('Cles    : OK')
        print('Version : 1.0.0')

    elif cmd == 'msg':
        if len(sys.argv) < 4:
            print('Usage: python main.py msg <node_id> <message>')
            return
        message = ' '.join(sys.argv[3:])
        if '/ask' in message:
            from src.messaging.gemini import ask_gemini
            print(ask_gemini('', message.replace('/ask', '').strip()))
            return
        from src.crypto.encryption import CryptoEngine
        engine    = CryptoEngine(keys)
        encrypted = engine.encrypt_message(message, keys['public_key'])
        print('[MSG] Chiffrement OK')
        print('[MSG] Ciphertext : ' + encrypted['ciphertext'][:30] + '...')
        print('[MSG] Signature  : ' + encrypted['signature'][:30] + '...')

    elif cmd == 'trust':
        if len(sys.argv) < 3:
            print('Usage: python main.py trust <node_id>')
            return
        from src.crypto.handshake import Handshake
        h = Handshake(keys)
        h.trust_peer(sys.argv[2], keys['public_key'])

    elif cmd == 'trusted':
        from src.crypto.handshake import Handshake
        h      = Handshake(keys)
        peers  = h.get_trusted_peers()
        if not peers:
            print('Aucun pair de confiance enregistre.')
            return
        print('NODE ID                    STATUT')
        print('-' * 40)
        for pid, info in peers.items():
            print(pid[:25] + '  Approuve')

    elif cmd == 'send':
        if len(sys.argv) < 3:
            print('Usage: python main.py send <fichier>')
            return
        from src.transfer.chunker import chunk_file
        chunk_file(sys.argv[2])

    elif cmd == 'test':
        print('[TEST 1] Cles...')
        keys = load_or_create_keys()
        print('  OK')

        print('[TEST 2] Chiffrement / Dechiffrement...')
        from src.crypto.encryption import CryptoEngine
        engine = CryptoEngine(keys)
        enc    = engine.encrypt_message('message secret', keys['public_key'])
        dec    = engine.decrypt_message(enc)
        assert dec == 'message secret', 'ECHEC dechiffrement'
        print('  OK')

        print('[TEST 3] Handshake...')
        from src.crypto.handshake import Handshake
        h = Handshake(keys)
        hello, eph_key = h.create_hello()
        session_key    = h.compute_session_key(eph_key, hello['ephemeral_pub'])
        assert len(session_key) == 32, 'ECHEC cle de session'
        print('  OK')

        print('[TEST 4] Web of Trust...')
        result = h.trust_peer('peer_test_id', keys['public_key'])
        assert result == True
        print('  OK')

        print('[TEST 5] Chunking...')
        with open('_tmp_test.bin', 'wb') as f:
            f.write(b'B' * 1048576)
        from src.transfer.chunker import chunk_file, reassemble_file
        m, c = chunk_file('_tmp_test.bin')
        reassemble_file(c, m)
        os.remove('_tmp_test.bin')
        print('  OK')

        print('')
        print('TOUS LES TESTS PASSES - Sprint 2 operationnel !')

if __name__ == '__main__':
    main()