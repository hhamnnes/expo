from flask import Flask, request, jsonify, render_template
import os
import base64
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

app = Flask(__name__)

# Simulert KEK (Key Encryption Key) som KMS "eier"
KEK = AESGCM.generate_key(bit_length=256)
kms_cipher = AESGCM(KEK)

@app.route('/')
def index():
    # Serverer frontend-filen
    return render_template('index.html')

@app.route('/encrypt', methods=['POST'])
def encrypt():
    data = request.json
    plaintext = data.get('text', '').encode('utf-8')

    # 1. Generer DEK (Data Encryption Key) i minnet
    dek = AESGCM.generate_key(bit_length=256)
    aesgcm = AESGCM(dek)
    nonce = os.urandom(12)

    # 2. Krypter selve dataen (payload)
    ciphertext = aesgcm.encrypt(nonce, plaintext, None)

    # 3. Wrap DEK med KEK (Envelope Encryption)
    kms_nonce = os.urandom(12)
    wrapped_dek = kms_cipher.encrypt(kms_nonce, dek, None)

    return jsonify({
        "plaintext": plaintext.decode('utf-8'),
        "dek_in_memory": dek.hex(),
        "ciphertext": base64.b64encode(nonce + ciphertext).decode('utf-8'),
        "wrapped_dek": base64.b64encode(kms_nonce + wrapped_dek).decode('utf-8')
    })

@app.route('/decrypt', methods=['POST'])
def decrypt():
    data = request.json
    ciphertext_raw = base64.b64decode(data.get('ciphertext'))
    wrapped_dek_raw = base64.b64decode(data.get('wrapped_dek'))

    nonce, ciphertext = ciphertext_raw[:12], ciphertext_raw[12:]
    kms_nonce, wrapped_dek = wrapped_dek_raw[:12], wrapped_dek_raw[12:]

    # 1. Pakk ut DEK (Unwrap) ved hjelp av KEK
    dek = kms_cipher.decrypt(kms_nonce, wrapped_dek, None)
    aesgcm = AESGCM(dek)

    # 2. Dekrypter data
    plaintext = aesgcm.decrypt(nonce, ciphertext, None)

    return jsonify({
        "dek_in_memory": dek.hex(),
        "plaintext": plaintext.decode('utf-8')
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)
    