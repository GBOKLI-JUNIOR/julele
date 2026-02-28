import hashlib
import os

CHUNK_SIZE = 524288

def chunk_file(filepath):
    chunks = []
    with open(filepath, 'rb') as f:
        content = f.read()

    file_id = hashlib.sha256(content).hexdigest()

    for i in range(0, len(content), CHUNK_SIZE):
        chunk_data = content[i:i + CHUNK_SIZE]
        chunks.append({
            'index': len(chunks),
            'hash':  hashlib.sha256(chunk_data).hexdigest(),
            'size':  len(chunk_data),
            'data':  chunk_data
        })

    manifest = {
        'file_id':   file_id,
        'filename':  os.path.basename(filepath),
        'size':      len(content),
        'nb_chunks': len(chunks),
        'chunks':    [{'index': c['index'], 'hash': c['hash'], 'size': c['size']} for c in chunks]
    }

    print('[TRANSFER] Fichier : ' + os.path.basename(filepath))
    print('[TRANSFER] Chunks  : ' + str(len(chunks)))
    print('[TRANSFER] File ID : ' + file_id[:20] + '...')
    return manifest, chunks

def reassemble_file(chunks_data, manifest, output_dir='.archipel/downloads'):
    os.makedirs(output_dir, exist_ok=True)
    chunks_data.sort(key=lambda x: x['index'])
    output_path = os.path.join(output_dir, manifest['filename'])

    with open(output_path, 'wb') as f:
        for chunk in chunks_data:
            if hashlib.sha256(chunk['data']).hexdigest() != chunk['hash']:
                raise ValueError('Chunk ' + str(chunk['index']) + ' corrompu!')
            f.write(chunk['data'])

    with open(output_path, 'rb') as f:
        final_hash = hashlib.sha256(f.read()).hexdigest()

    if final_hash == manifest['file_id']:
        print('[TRANSFER] Fichier reconstruit OK -> ' + output_path)
    else:
        print('[TRANSFER] ERREUR SHA-256 incorrect!')
    return output_path