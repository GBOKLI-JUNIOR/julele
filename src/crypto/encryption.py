import nacl.public
import nacl.signing

class CryptoEngine:
    def __init__(self, keys):
        self.signing_key = nacl.signing.SigningKey(bytes.fromhex(keys['signing_key']))
        self.private_key = nacl.public.PrivateKey(bytes.fromhex(keys['private_key']))
        self.public_key  = self.private_key.public_key
        self.node_id     = keys['verify_key']

    def encrypt_message(self, plaintext, recipient_pub_hex):
        recipient_pub = nacl.public.PublicKey(bytes.fromhex(recipient_pub_hex))
        box           = nacl.public.Box(self.private_key, recipient_pub)
        encrypted     = box.encrypt(plaintext.encode())
        signature     = self.signing_key.sign(encrypted).signature
        return {
            'ciphertext': encrypted.hex(),
            'signature':  signature.hex(),
            'sender_pub': bytes(self.public_key).hex()
        }

    def decrypt_message(self, payload):
        sender_pub = nacl.public.PublicKey(bytes.fromhex(payload['sender_pub']))
        box        = nacl.public.Box(self.private_key, sender_pub)
        decrypted  = box.decrypt(bytes.fromhex(payload['ciphertext']))
        return decrypted.decode()