import nacl.public
import nacl.signing
import nacl.utils
import hashlib
import json
import os

TRUST_FILE = '.archipel/trust.json'

class Handshake:
    def __init__(self, keys):
        self.signing_key = nacl.signing.SigningKey(bytes.fromhex(keys['signing_key']))
        self.private_key = nacl.public.PrivateKey(bytes.fromhex(keys['private_key']))
        self.node_id     = keys['verify_key']
        self.trust_store = self._load_trust()

    def _load_trust(self):
        try:
            with open(TRUST_FILE) as f:
                return json.load(f)
        except:
            return {}

    def _save_trust(self):
        os.makedirs('.archipel', exist_ok=True)
        with open(TRUST_FILE, 'w') as f:
            json.dump(self.trust_store, f, indent=2)

    def create_hello(self):
        ephemeral_key = nacl.public.PrivateKey.generate()
        hello = {
            'node_id':       self.node_id,
            'ephemeral_pub': bytes(ephemeral_key.public_key).hex()
        }
        msg               = json.dumps(hello).encode()
        signed            = self.signing_key.sign(msg)
        hello['signature'] = signed.signature.hex()
        print('[HANDSHAKE] HELLO cree pour node ' + self.node_id[:16] + '...')
        return hello, ephemeral_key

    def compute_session_key(self, my_ephemeral_priv, their_ephemeral_pub_hex):
        their_pub    = nacl.public.PublicKey(bytes.fromhex(their_ephemeral_pub_hex))
        box          = nacl.public.Box(my_ephemeral_priv, their_pub)
        shared       = bytes(box)
        session_key  = hashlib.sha256(shared + b'archipel-v1').digest()
        print('[HANDSHAKE] Cle de session derivee OK')
        return session_key

    def trust_peer(self, peer_node_id, peer_public_key_hex):
        if peer_node_id not in self.trust_store:
            self.trust_store[peer_node_id] = {
                'public_key': peer_public_key_hex,
                'trusted':    True
            }
            self._save_trust()
            print('[TRUST] Nouveau pair enregistre (TOFU) : ' + peer_node_id[:16] + '...')
        else:
            stored = self.trust_store[peer_node_id]['public_key']
            if stored != peer_public_key_hex:
                print('[TRUST] ALERTE MITM detecte sur : ' + peer_node_id[:16] + '...')
                return False
            print('[TRUST] Pair connu et verifie : ' + peer_node_id[:16] + '...')
        return True

    def revoke_peer(self, peer_node_id):
        if peer_node_id in self.trust_store:
            self.trust_store[peer_node_id]['trusted'] = False
            self._save_trust()
            print('[TRUST] Pair revoque : ' + peer_node_id[:16] + '...')

    def get_trusted_peers(self):
        return {k: v for k, v in self.trust_store.items() if v.get('trusted')}