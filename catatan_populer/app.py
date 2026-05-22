import redis
from pymongo import MongoClient
import json
import os

# Memastikan direktori database tersedia untuk ekspor JSON
os.makedirs('database', exist_ok=True)

# 1. INISIALISASI KONEKSI PANGKALAN DATA
# Menghubungkan ke MongoDB (Penyimpanan Permanen)
mongo_client = MongoClient('mongodb://localhost:27017/')
db = mongo_client['catatan_db']
koleksi_catatan = db['catatan']

# Menghubungkan ke Redis (Penyimpanan Cache In-Memory)
r = redis.Redis(host='localhost', port=6379, decode_responses=True)

# Membersihkan data lama agar simulasi berjalan bersih
koleksi_catatan.delete_many({})
r.delete("catatan_populer")

def buat_catatan(id_catatan, judul, isi, penulis):
    """Menyimpan data utuh ke MongoDB dan mendaftarkannya ke Redis"""
    dokumen = {"id": id_catatan, "judul": judul, "isi": isi, "penulis": penulis}
    koleksi_catatan.insert_one(dokumen)
    print(f"[MongoDB] Catatan '{judul}' berhasil disimpan.")
    r.zadd("catatan_populer", {judul: 0})

def baca_catatan(judul):
    """Mensimulasikan user membaca catatan, menambah skor popularitas di Redis"""
    r.zincrby("catatan_populer", 1, judul)
    print(f"[Redis] Catatan '{judul}' baru saja dibaca! (+1 views)")

def tampilkan_leaderboard():
    """Mengambil daftar catatan paling populer dari Redis"""
    populer = r.zrevrange("catatan_populer", 0, -1, withscores=True)
    print("\n=== DAFTAR CATATAN TERPOPULER ===")
    for peringkat, (judul, skor) in enumerate(populer, start=1):
        print(f"{peringkat}. {judul} | Total Views: {int(skor)}")

def eksport_simulasi_json():
    """Mengekspor isi database ke folder 'database/' sebagai bukti"""
    # Ekspor MongoDB
    data_mongo = list(koleksi_catatan.find({}, {"_id": 0}))
    with open('database/mongodb_data.json', 'w') as f:
        json.dump(data_mongo, f, indent=4)
        
    # Ekspor Redis
    data_redis = r.zrevrange("catatan_populer", 0, -1, withscores=True)
    format_redis = {judul: int(skor) for judul, skor in data_redis}
    with open('database/redis_data.json', 'w') as f:
        json.dump(format_redis, f, indent=4)
        
    print("\n[Sistem] Simulasi JSON berhasil diekspor ke folder 'database/'.")

# ==========================================
# SKENARIO EKSEKUSI APLIKASI
# ==========================================
print("Memulai Simulasi...\n")

buat_catatan("N01", "Arsitektur Microservices", "Microservices memecah aplikasi monolitik...", "Nabil")
buat_catatan("N02", "Tutorial React Hooks", "Gunakan useEffect untuk side effects.", "Nabil")
buat_catatan("N03", "Mengenal Redis", "Redis adalah Key-Value store yang sangat cepat.", "Nabil")

print("\n--- Mensimulasikan Lalu Lintas Pembaca ---")
baca_catatan("Mengenal Redis")
baca_catatan("Tutorial React Hooks")
baca_catatan("Mengenal Redis")
baca_catatan("Mengenal Redis")
baca_catatan("Arsitektur Microservices")
baca_catatan("Tutorial React Hooks")

tampilkan_leaderboard()
eksport_simulasi_json()