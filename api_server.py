import sys
import os  # Import library os
from flask import Flask, jsonify
from flask_cors import CORS
from routeros_api import RouterOsApiPool
from routeros_api.exceptions import RouterOsApiConnectionError

# --- KONFIGURASI ---
# Ambil data dari Environment Variables (dijamin aman)
MIKROTIK_HOST = os.environ.get('id-29.tunnel.web.id')
MIKROTIK_PORT = int(os.environ.get('9948', 9948)) # Menggunakan port 9948 sebagai default
MIKROTIK_USER = os.environ.get('admin1')
MIKROTIK_PASS = os.environ.get('1212')
# --------------------

# Inisialisasi aplikasi Flask
app = Flask(__name__)
CORS(app) 

# --- KONEKSI KE MIKROTIK ---
api = None
try:
    if not all([MIKROTIK_HOST, MIKROTIK_USER, MIKROTIK_PASS]):
        print("GAGAL: Variabel MIKROTIK_HOST, USER, atau PASS belum diatur!")
        sys.exit(1)
        
    print(f"Mencoba terhubung ke {MIKROTIK_HOST}:{MIKROTIK_PORT}...")
    api_pool = RouterOsApiPool(
        MIKROTIK_HOST,
        username=MIKROTIK_USER,
        password=MIKROTIK_PASS,
        port=MIKROTIK_PORT,
        plaintext_login=True 
    )
    api = api_pool.get_api()
    print(f"Berhasil terhubung ke MikroTik di {MIKROTIK_HOST}")
except Exception as e:
    print(f"GAGAL terhubung ke MikroTik: {e}")
    api = None
    sys.exit(1)
# ---------------------------

# === DEFINISI ENDPOINT API ===
@app.route('/api/resources')
def get_resources():
    if not api: return jsonify({'error': 'Koneksi API MikroTik tidak tersedia'}), 500
    try:
        resource_data = api.get_resource('/system/resource').get()
        return jsonify(resource_data[0])
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/interfaces')
def get_interfaces():
    if not api: return jsonify({'error': 'Koneksi API MikroTik tidak tersedia'}), 500
    try:
        interface_data = api.get_resource('/interface').get()
        return jsonify(interface_data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Endpoint untuk mengetes server
@app.route('/')
def home():
    return "Server API MikroTik berjalan."