import os
from pathlib import Path
from typing import List, Optional, Any
from datetime import datetime, timezone

import requests
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from pymongo import MongoClient

BASE_DIR = Path(__file__).resolve().parent.parent

# Helper function to load dotenv manually
def load_dotenv():
    env_path = BASE_DIR / '.env'
    if env_path.exists():
        with open(env_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith('#'):
                    continue
                if '=' in line:
                    key, val = line.split('=', 1)
                    key = key.strip()
                    if key not in os.environ:
                        os.environ[key] = val.strip()

# Load configuration
load_dotenv()

MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017/")
DB_NAME = os.getenv("DB_NAME", "smart_warehouse")
ESP32_IP = os.getenv("ESP32_IP", "192.168.1.50")
MOCK_ESP32 = os.getenv("MOCK_ESP32", "True").lower() == "true"

app = FastAPI(
    title='Warehouse Backend v2.0',
    description='API MongoDB pour la gestion des produits et pilotage Wi-Fi de l\'ESP32.',
    version='2.0.0'
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)

# Pydantic Schemas
class Product(BaseModel):
    id: str
    product_id: str
    name: str
    brand: Optional[str] = None
    type: str
    selling_price: Optional[int] = None
    mrp: Optional[int] = None
    discount: Optional[str] = None
    ratings: Optional[float] = None
    num_ratings: Optional[int] = None
    num_reviews: Optional[int] = None
    details: Optional[Any] = None
    image_url: Optional[str] = None
    case_id: Optional[str] = None
    rotation_class: Optional[str] = None
    sales_volume: Optional[int] = None

class Case(BaseModel):
    case_id: str
    row_letter: str
    column_num: int
    is_occupied: bool

class AssignRequest(BaseModel):
    product_id: str
    case_id: str

# MongoDB Client
def get_db():
    client = MongoClient(MONGODB_URI)
    return client[DB_NAME]

def rotation_class_from_case(case_id: Optional[str]) -> Optional[str]:
    if not case_id or len(case_id) < 2:
        return None
    row = case_id[0].upper()
    if row in ('A', 'B', 'C'):
        return row
    return None

def product_from_doc(doc: dict) -> Product:
    case_id = doc.get("case_id")
    rotation_class = rotation_class_from_case(case_id)
    
    # Handle details field (can be list, dict, or string in NoSQL)
    details_val = doc.get("details")
    if isinstance(details_val, list):
         # format as list representation string if expected by client or keep flexible
         details_val = ", ".join(details_val)
         
    return Product(
        id=doc['product_id'],
        product_id=doc['product_id'],
        name=doc['name'],
        brand=doc.get('brand'),
        type=doc['type'],
        selling_price=doc.get('selling_price'),
        mrp=doc.get('mrp'),
        discount=doc.get('discount'),
        ratings=doc.get('ratings'),
        num_ratings=doc.get('num_ratings'),
        num_reviews=doc.get('num_reviews'),
        details=details_val,
        image_url=doc.get('image_url'),
        case_id=case_id,
        rotation_class=rotation_class,
        sales_volume=doc.get('num_ratings') if doc.get('num_ratings') is not None else doc.get('num_reviews'),
    )

class ConfigUpdate(BaseModel):
    esp32_ip: str
    mock_esp32: bool

# MongoDB Dynamic Configuration
def get_config():
    db = get_db()
    config = db.config.find_one({"_id": "system_config"})
    if not config:
        config = {
            "_id": "system_config",
            "esp32_ip": ESP32_IP,
            "mock_esp32": MOCK_ESP32
        }
        db.config.insert_one(config)
    return config

# --- ESP32 Wi-Fi Communication ---
def send_esp32_command(case_id: str, color: str, action: str):
    config = get_config()
    esp32_ip = config.get("esp32_ip", "192.168.1.50")
    mock_mode = config.get("mock_esp32", True)
    
    esp32_url = f"http://{esp32_ip}/allumer"
    params = {"case": case_id, "color": color, "action": action}
    
    print(f"[ESP32] Envoi de la commande Wi-Fi: {esp32_url} avec params={params}")
    if mock_mode:
        print(f"[ESP32][SIMULATION] Commande simulee avec succes pour la case {case_id} ({color}, {action})")
        return
        
    try:
        response = requests.get(esp32_url, params=params, timeout=3)
        if response.status_code == 200:
            print(f"[ESP32] Commande executee par l'ESP32 avec succes : {response.text}")
        else:
            print(f"[ESP32] L'ESP32 a retourne une erreur (status={response.status_code}) : {response.text}")
    except Exception as e:
        print(f"[ESP32] Echec de la connexion sans fil a l'ESP32 ({esp32_url}) : {e}")

# --- API ENDPOINTS ---

@app.get('/health')
def health() -> dict:
    try:
        db = get_db()
        db.command('ping')
        db_status = "connected"
    except Exception as e:
        db_status = f"error: {str(e)}"
        
    config = get_config()
    return {
        'status': 'ok',
        'database': db_status,
        'db_name': DB_NAME,
        'esp32_ip': config.get("esp32_ip"),
        'mock_esp32': config.get("mock_esp32")
    }

@app.get('/hardware/status')
def get_hardware_status() -> dict:
    config = get_config()
    esp32_ip = config.get("esp32_ip", "192.168.1.50")
    mock_mode = config.get("mock_esp32", True)
    return {
        "controller": "ESP32 Controller",
        "connection": "Wi-Fi (Sans Fil)",
        "ip_address": esp32_ip,
        "status": "Simulation Active" if mock_mode else "Connecte",
        "mock_mode": mock_mode
    }

@app.get('/config')
def get_system_config():
    config = get_config()
    return {
        "esp32_ip": config.get("esp32_ip"),
        "mock_esp32": config.get("mock_esp32")
    }

@app.post('/config')
def update_system_config(data: ConfigUpdate):
    db = get_db()
    db.config.update_one(
        {"_id": "system_config"},
        {"$set": {
            "esp32_ip": data.esp32_ip,
            "mock_esp32": data.mock_esp32
        }},
        upsert=True
    )
    return {"status": "ok", "message": "Configuration mise a jour avec succes"}

@app.get('/products', response_model=List[Product])
def list_products(type: Optional[str] = None, case_id: Optional[str] = None):
    db = get_db()
    query = {}
    if type:
        query['type'] = type
    if case_id:
        query['case_id'] = case_id
        
    docs = db.products.find(query)
    return [product_from_doc(doc) for doc in docs]

@app.get('/products/{product_id}', response_model=Product)
def get_product(product_id: str):
    db = get_db()
    doc = db.products.find_one({"product_id": product_id})
    if not doc:
        raise HTTPException(status_code=404, detail='Produit non trouve')
    return product_from_doc(doc)

@app.get('/cases', response_model=List[Case])
def list_cases():
    db = get_db()
    docs = db.cases.find().sort([('row_letter', 1), ('column_num', 1)])
    
    # We dynamically check if there is any product inside each case
    cases_list = []
    for doc in docs:
        case_id = doc['case_id']
        count = db.products.count_documents({"case_id": case_id})
        cases_list.append(Case(
            case_id=case_id,
            row_letter=doc['row_letter'],
            column_num=doc['column_num'],
            is_occupied=count > 0
        ))
    return cases_list

@app.get('/cases/{case_id}', response_model=Case)
def get_case(case_id: str):
    db = get_db()
    doc = db.cases.find_one({"case_id": case_id})
    if not doc:
        raise HTTPException(status_code=404, detail='Case non trouvee')
        
    count = db.products.count_documents({"case_id": case_id})
    return Case(
        case_id=doc['case_id'],
        row_letter=doc['row_letter'],
        column_num=doc['column_num'],
        is_occupied=count > 0
    )

@app.get('/cases/{case_id}/products', response_model=List[Product])
def get_products_by_case(case_id: str):
    db = get_db()
    docs = db.products.find({"case_id": case_id})
    return [product_from_doc(doc) for doc in docs]

@app.post('/assign', response_model=Product)
def assign_product(data: AssignRequest):
    db = get_db()
    
    case = db.cases.find_one({"case_id": data.case_id})
    if not case:
        raise HTTPException(status_code=404, detail='Case cible introuvable')

    product = db.products.find_one({"product_id": data.product_id})
    if not product:
        raise HTTPException(status_code=404, detail='Produit introuvable')

    db.products.update_one(
        {"product_id": data.product_id},
        {"$set": {"case_id": data.case_id}}
    )
    
    db.assignments.insert_one({
        "product_id": data.product_id,
        "case_id": data.case_id,
        "assigned_at": datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S'),
        "status": "active"
    })

    updated_doc = db.products.find_one({"product_id": data.product_id})
    return product_from_doc(updated_doc)

@app.get('/search', response_model=List[Product])
def search_products(q: str):
    db = get_db()
    # Case-insensitive regex search
    regex_query = {"$regex": q, "$options": "i"}
    query = {
        "$or": [
            {"name": regex_query},
            {"brand": regex_query},
            {"type": regex_query}
        ]
    }
    docs = db.products.find(query)
    return [product_from_doc(doc) for doc in docs]

@app.post('/products/{product_id}/activate')
def activate_led(product_id: str, mode: str, background_tasks: BackgroundTasks):
    db = get_db()
    product = db.products.find_one({"product_id": product_id})
    if not product:
        raise HTTPException(status_code=404, detail='Produit non trouve')
        
    case_id = product.get("case_id")
    if not case_id:
        raise HTTPException(status_code=400, detail='Le produit n\'est affecte a aucune case')
        
    if mode == "put":
        color = "blue"
        action = "on"
    elif mode == "pick":
        color = "white"
        action = "blink"
    else:
        raise HTTPException(status_code=400, detail='Mode d\'activation invalide (doit etre "put" ou "pick")')
        
    # Queue the Wi-Fi HTTP request non-blockingly
    background_tasks.add_task(send_esp32_command, case_id, color, action)
    
    return {
        "status": "ok",
        "case_id": case_id,
        "color": color,
        "action": action,
        "mode": mode,
        "esp32_ip": ESP32_IP,
        "mock": MOCK_ESP32
    }
