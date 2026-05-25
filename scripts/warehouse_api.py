from pathlib import Path
from typing import List, Optional

import sqlite3
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / 'data' / 'flipkart_inventory.sqlite'

app = FastAPI(
    title='Warehouse Backend',
    description='API SQLite pour la gestion des produits et des cases du projet d\'entrepôt.',
    version='1.0.0'
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)


class Product(BaseModel):
    id: str
    name: str
    brand: Optional[str]
    type: str
    selling_price: Optional[int]
    mrp: Optional[int]
    discount: Optional[str]
    ratings: Optional[float]
    num_ratings: Optional[int]
    num_reviews: Optional[int]
    details: Optional[str]
    image_url: Optional[str]
    case_id: Optional[str]
    rotation_class: Optional[str]
    sales_volume: Optional[int]


class Case(BaseModel):
    case_id: str
    row_letter: str
    column_num: int
    is_occupied: bool


class AssignRequest(BaseModel):
    product_id: str
    case_id: str


def get_db_connection() -> sqlite3.Connection:
    if not DB_PATH.exists():
        raise FileNotFoundError(f'Base de données introuvable : {DB_PATH}')
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def rotation_class_from_case(case_id: Optional[str]) -> Optional[str]:
    if not case_id or len(case_id) < 2:
        return None
    row = case_id[0].upper()
    if row == 'A':
        return 'A'
    if row == 'B':
        return 'B'
    if row == 'C':
        return 'C'
    return None


def product_from_row(row: sqlite3.Row) -> Product:
    case_id = row['case_id']
    rotation_class = rotation_class_from_case(case_id)
    return Product(
        id=row['product_id'],
        name=row['name'],
        brand=row['brand'],
        type=row['type'],
        selling_price=row['selling_price'],
        mrp=row['mrp'],
        discount=row['discount'],
        ratings=row['ratings'],
        num_ratings=row['num_ratings'],
        num_reviews=row['num_reviews'],
        details=row['details'],
        image_url=row['image_url'],
        case_id=case_id,
        rotation_class=rotation_class,
        sales_volume=row['num_ratings'] if row['num_ratings'] is not None else row['num_reviews'],
    )


@app.get('/health')
def health() -> dict:
    return {'status': 'ok', 'database': str(DB_PATH)}


@app.get('/products', response_model=List[Product])
def list_products(type: Optional[str] = None, case_id: Optional[str] = None):
    query = 'SELECT * FROM products'
    filters = []
    params: List[object] = []

    if type:
        filters.append('type = ?')
        params.append(type)
    if case_id:
        filters.append('case_id = ?')
        params.append(case_id)

    if filters:
        query += ' WHERE ' + ' AND '.join(filters)

    with get_db_connection() as conn:
        cursor = conn.execute(query, params)
        rows = cursor.fetchall()

    return [product_from_row(row) for row in rows]


@app.get('/products/{product_id}', response_model=Product)
def get_product(product_id: str):
    with get_db_connection() as conn:
        row = conn.execute('SELECT * FROM products WHERE product_id = ?', (product_id,)).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail='Produit non trouvé')
    return product_from_row(row)


@app.get('/cases', response_model=List[Case])
def list_cases():
    with get_db_connection() as conn:
        rows = conn.execute('SELECT * FROM cases ORDER BY row_letter, column_num').fetchall()
    return [Case(
        case_id=row['case_id'],
        row_letter=row['row_letter'],
        column_num=row['column_num'],
        is_occupied=bool(row['is_occupied']),
    ) for row in rows]


@app.get('/cases/{case_id}', response_model=Case)
def get_case(case_id: str):
    with get_db_connection() as conn:
        row = conn.execute('SELECT * FROM cases WHERE case_id = ?', (case_id,)).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail='Case non trouvée')
    return Case(
        case_id=row['case_id'],
        row_letter=row['row_letter'],
        column_num=row['column_num'],
        is_occupied=bool(row['is_occupied']),
    )


@app.get('/cases/{case_id}/products', response_model=List[Product])
def get_products_by_case(case_id: str):
    with get_db_connection() as conn:
        rows = conn.execute('SELECT * FROM products WHERE case_id = ?', (case_id,)).fetchall()
    return [product_from_row(row) for row in rows]


@app.post('/assign', response_model=Product)
def assign_product(data: AssignRequest):
    with get_db_connection() as conn:
        case_row = conn.execute('SELECT * FROM cases WHERE case_id = ?', (data.case_id,)).fetchone()
        if not case_row:
            raise HTTPException(status_code=404, detail='Case cible introuvable')

        product_row = conn.execute('SELECT * FROM products WHERE product_id = ?', (data.product_id,)).fetchone()
        if not product_row:
            raise HTTPException(status_code=404, detail='Produit introuvable')

        conn.execute(
            'UPDATE products SET case_id = ? WHERE product_id = ?',
            (data.case_id, data.product_id),
        )
        conn.execute(
            'INSERT INTO assignments (product_id, case_id, assigned_at, status) VALUES (?, ?, datetime("now"), ?)',
            (data.product_id, data.case_id, 'active'),
        )
        conn.commit()

        updated_row = conn.execute('SELECT * FROM products WHERE product_id = ?', (data.product_id,)).fetchone()
    return product_from_row(updated_row)


@app.get('/search', response_model=List[Product])
def search_products(q: str):
    search_term = f'%{q}%'
    with get_db_connection() as conn:
        rows = conn.execute(
            'SELECT * FROM products WHERE name LIKE ? OR brand LIKE ? OR details LIKE ?',
            (search_term, search_term, search_term),
        ).fetchall()
    return [product_from_row(row) for row in rows]
