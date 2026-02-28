import nacl.signing
import nacl.public
import json
import os

def generate_node_keys():
    signing_key = nacl.signing.SigningKey.generate()
    verify_key  = signing_key.verify_key
    private_key = nacl.public.PrivateKey.generate()
    public_key  = private_key.public_key

    keys = {
        'signing_key': signing_key.encode().hex(),
        'verify_key':  verify_key.encode().hex(),
        'private_key': bytes(private_key).hex(),
        'public_key':  bytes(public_key).hex()
    }

    os.makedirs('.archipel', exist_ok=True)
    with open('.archipel/keys.json', 'w') as f:
        json.dump(keys, f, indent=2)

    print('[CRYPTO] Cles generees OK')
    print(f'[CRYPTO] Node ID : ' + keys['verify_key'][:20] + '...')
    return keys

def load_keys():
    try:
        with open('.archipel/keys.json') as f:
            return json.load(f)
    except FileNotFoundError:
        print('[CRYPTO] Aucune cle, generation...')
        return generate_node_keys()

if __name__ == '__main__':
    generate_node_keys()