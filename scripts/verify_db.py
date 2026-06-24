import os
from pathlib import Path
from pymongo import MongoClient

BASE = Path(__file__).resolve().parent.parent

def load_dotenv():
    env_path = BASE / '.env'
    if env_path.exists():
        with open(env_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith('#'):
                    continue
                if '=' in line:
                    key, val = line.split('=', 1)
                    os.environ[key.strip()] = val.strip()

load_dotenv()
MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017/")
DB_NAME = os.getenv("DB_NAME", "smart_warehouse")

try:
    client = MongoClient(MONGODB_URI, serverSelectionTimeoutMS=2000)
    db = client[DB_NAME]
    
    print("=== RAPPORT DE VERIFICATION MONGODB ===")
    print(f"Connexion  : {MONGODB_URI}")
    print(f"Base de DB : {DB_NAME}")
    
    print("\nCollections existantes :")
    print(db.list_collection_names())
    
    p_count = db.products.count_documents({})
    c_count = db.cases.count_documents({})
    a_count = db.assignments.count_documents({})
    
    print(f"\nNombre de documents :")
    print(f"  - Produits    : {p_count}")
    print(f"  - Cases       : {c_count}")
    print(f"  - Assignations: {a_count}")
    
    if p_count > 0:
        print("\nExemple de document Produit (Laptop) :")
        sample = db.products.find_one({"type": "laptop"})
        if sample:
            for k, v in sample.items():
                print(f"  {k}: {v}")
except Exception as e:
    print(f"[ERROR] Erreur de connexion a MongoDB : {e}")
