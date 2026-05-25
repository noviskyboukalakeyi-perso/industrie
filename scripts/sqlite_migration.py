import sqlite3
from datetime import datetime
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent.parent
CSV_FILE = BASE / 'data' / 'flipkart_310_mix_with_ids.csv'
DB_FILE = BASE / 'data' / 'flipkart_inventory.sqlite'

TYPE_CATEGORY_MAP = {
    'laptop': 1,
    'phone': 2,
    'watch': 3,
}

CATEGORY_ROWS = [
    (1, 'laptop', 'Portable computer devices'),
    (2, 'phone', 'Smartphones and mobile phones'),
    (3, 'watch', 'Smartwatches and wearable devices'),
]

CASE_ROWS = [
    ('A1', 'A', 1),
    ('A2', 'A', 2),
    ('A3', 'A', 3),
    ('B1', 'B', 1),
    ('B2', 'B', 2),
    ('B3', 'B', 3),
    ('C1', 'C', 1),
    ('C2', 'C', 2),
    ('C3', 'C', 3),
]

CREATE_TABLES_SQL = [
    """
    CREATE TABLE IF NOT EXISTS categories (
        category_id INTEGER PRIMARY KEY,
        name TEXT NOT NULL UNIQUE,
        description TEXT
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS cases (
        case_id TEXT PRIMARY KEY,
        row_letter TEXT NOT NULL,
        column_num INTEGER NOT NULL,
        is_occupied INTEGER NOT NULL DEFAULT 0
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS products (
        product_id TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        brand TEXT,
        selling_price INTEGER,
        mrp INTEGER,
        discount TEXT,
        ratings REAL,
        num_ratings INTEGER,
        num_reviews INTEGER,
        details TEXT,
        type TEXT NOT NULL,
        image_url TEXT,
        category_id INTEGER,
        case_id TEXT,
        FOREIGN KEY(category_id) REFERENCES categories(category_id),
        FOREIGN KEY(case_id) REFERENCES cases(case_id)
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS assignments (
        assignment_id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_id TEXT NOT NULL,
        case_id TEXT NOT NULL,
        assigned_at TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'active',
        FOREIGN KEY(product_id) REFERENCES products(product_id),
        FOREIGN KEY(case_id) REFERENCES cases(case_id)
    );
    """,
]


def create_schema(connection: sqlite3.Connection) -> None:
    connection.execute('PRAGMA foreign_keys = ON;')
    for sql in CREATE_TABLES_SQL:
        connection.executescript(sql)
    connection.commit()


def insert_categories(connection: sqlite3.Connection) -> None:
    connection.executemany(
        'INSERT OR IGNORE INTO categories (category_id, name, description) VALUES (?, ?, ?);',
        CATEGORY_ROWS,
    )
    connection.commit()


def insert_cases(connection: sqlite3.Connection) -> None:
    connection.executemany(
        'INSERT OR IGNORE INTO cases (case_id, row_letter, column_num, is_occupied) VALUES (?, ?, ?, 0);',
        CASE_ROWS,
    )
    connection.commit()


def load_products(connection: sqlite3.Connection, df: pd.DataFrame) -> int:
    df = df.copy()
    df['selling_price'] = pd.to_numeric(df['Selling Price'], errors='coerce').astype('Int64')
    df['mrp'] = pd.to_numeric(df['MRP'], errors='coerce').astype('Int64')
    df['ratings'] = pd.to_numeric(df['Ratings'], errors='coerce')
    df['num_ratings'] = pd.to_numeric(df['num_ratings'], errors='coerce').astype('Int64')
    df['num_reviews'] = pd.to_numeric(df['num_reviews'], errors='coerce').astype('Int64')
    df['category_id'] = df['type'].map(TYPE_CATEGORY_MAP)

    rows = []
    for _, row in df.iterrows():
        rows.append(
            (
                row['product_id'],
                row['Name'],
                row.get('Brand'),
                int(row['selling_price']) if pd.notna(row['selling_price']) else None,
                int(row['mrp']) if pd.notna(row['mrp']) else None,
                row.get('Discount'),
                float(row['ratings']) if pd.notna(row['ratings']) else None,
                int(row['num_ratings']) if pd.notna(row['num_ratings']) else None,
                int(row['num_reviews']) if pd.notna(row['num_reviews']) else None,
                row.get('Details'),
                row['type'],
                row.get('image_url'),
                int(row['category_id']) if pd.notna(row['category_id']) else None,
                row.get('case_id'),
            )
        )

    connection.executemany(
        '''
        INSERT OR REPLACE INTO products (
            product_id, name, brand, selling_price, mrp, discount,
            ratings, num_ratings, num_reviews, details, type, image_url,
            category_id, case_id
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
        ''',
        rows,
    )
    connection.commit()
    return len(rows)


def load_assignments(connection: sqlite3.Connection, df: pd.DataFrame) -> int:
    now = datetime.utcnow().isoformat(timespec='seconds')
    rows = []
    for _, row in df.iterrows():
        if pd.isna(row.get('product_id')) or pd.isna(row.get('case_id')):
            continue
        rows.append((row['product_id'], row['case_id'], now, 'active'))

    connection.executemany(
        '''
        INSERT INTO assignments (product_id, case_id, assigned_at, status)
        VALUES (?, ?, ?, ?);
        ''',
        rows,
    )
    connection.commit()
    return len(rows)


def main() -> None:
    if not CSV_FILE.exists():
        raise FileNotFoundError(f'Input file not found: {CSV_FILE}')

    df = pd.read_csv(CSV_FILE, encoding='utf-8')
    if 'product_id' not in df.columns or 'case_id' not in df.columns:
        raise ValueError('CSV must contain product_id and case_id columns')

    DB_FILE.parent.mkdir(parents=True, exist_ok=True)
    if DB_FILE.exists():
        DB_FILE.unlink()

    with sqlite3.connect(DB_FILE) as conn:
        create_schema(conn)
        insert_categories(conn)
        insert_cases(conn)
        product_count = load_products(conn, df)
        assignment_count = load_assignments(conn, df)

    print(f'✅ SQLite database created at: {DB_FILE}')
    print(f'   - products loaded: {product_count}')
    print(f'   - assignments loaded: {assignment_count}')
    print(f'   - cases created: {len(CASE_ROWS)}')
    print(f'   - categories created: {len(CATEGORY_ROWS)}')


if __name__ == '__main__':
    main()
