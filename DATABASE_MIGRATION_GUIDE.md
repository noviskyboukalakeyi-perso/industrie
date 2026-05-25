# Guide : Migration vers la Base de Données

## Étape 1 : Schéma de Base de Données

### PostgreSQL (recommandé)

```sql
-- Table des catégories
CREATE TABLE categories (
    category_id SERIAL PRIMARY KEY,
    name VARCHAR(50) NOT NULL,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Table des produits
CREATE TABLE products (
    product_id VARCHAR(20) PRIMARY KEY,
    name VARCHAR(500) NOT NULL,
    brand VARCHAR(100),
    selling_price INTEGER,
    mrp INTEGER,
    discount VARCHAR(20),
    ratings DECIMAL(3,1),
    num_ratings INTEGER,
    num_reviews INTEGER,
    details TEXT,
    type VARCHAR(50) NOT NULL,
    image_url VARCHAR(1000),
    category_id INTEGER REFERENCES categories(category_id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Table des cases (emplacement physique)
CREATE TABLE cases (
    case_id VARCHAR(10) PRIMARY KEY,
    row_letter VARCHAR(1) NOT NULL,  -- A, B, C
    column_num INTEGER NOT NULL,      -- 1, 2, 3
    is_occupied BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Table d'assignation produit <-> case
CREATE TABLE assignments (
    assignment_id SERIAL PRIMARY KEY,
    product_id VARCHAR(20) REFERENCES products(product_id) ON DELETE CASCADE,
    case_id VARCHAR(10) REFERENCES cases(case_id) ON DELETE CASCADE,
    assigned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    removed_at TIMESTAMP,
    status VARCHAR(20) DEFAULT 'active'  -- active, inactive, moved
);

-- Index pour requêtes rapides
CREATE INDEX idx_products_type ON products(type);
CREATE INDEX idx_products_category ON products(category_id);
CREATE INDEX idx_assignments_case ON assignments(case_id);
CREATE INDEX idx_assignments_product ON assignments(product_id);
CREATE INDEX idx_assignments_status ON assignments(status);
```

## Étape 2 : Migration des Données

### Via Python avec SQLAlchemy

```python
# db_migration.py
import pandas as pd
from sqlalchemy import create_engine
import sys

DATABASE_URL = "postgresql://user:password@localhost/entrepot"

def migrate_data():
    # Charger le CSV final
    df = pd.read_csv('data/processed/flipkart_310_mix_with_ids.csv')
    
    # Créer connexion
    engine = create_engine(DATABASE_URL)
    
    # Insérer les produits
    products_df = df[[
        'product_id', 'name', 'brand', 'selling_price', 'mrp',
        'discount', 'ratings', 'num_ratings', 'num_reviews',
        'details', 'type', 'image_url'
    ]].copy()
    
    products_df.to_sql('products', engine, if_exists='append', index=False)
    
    # Insérer les cases
    cases = []
    for row in ['A', 'B', 'C']:
        for col in [1, 2, 3]:
            cases.append({'case_id': f'{row}{col}', 'row_letter': row, 'column_num': col})
    
    cases_df = pd.DataFrame(cases)
    cases_df.to_sql('cases', engine, if_exists='append', index=False)
    
    # Insérer les assignations
    assignments_df = df[['product_id', 'case_id']].copy()
    assignments_df['status'] = 'active'
    assignments_df.to_sql('assignments', engine, if_exists='append', index=False)
    
    print(f"✅ Migré {len(df)} produits et {len(cases)} cases")

if __name__ == '__main__':
    migrate_data()
```

## Étape 3 : Requêtes Utiles

```sql
-- Tous les produits d'une case
SELECT p.*, a.assigned_at
FROM products p
JOIN assignments a ON p.product_id = a.product_id
WHERE a.case_id = 'A1' AND a.status = 'active';

-- Produits par type et classe
SELECT type, COUNT(*) as count
FROM products
WHERE type = 'laptop'
GROUP BY type;

-- Cases vides
SELECT c.case_id
FROM cases c
LEFT JOIN assignments a ON c.case_id = a.case_id AND a.status = 'active'
WHERE a.assignment_id IS NULL;

-- Produits sans image
SELECT product_id, name
FROM products
WHERE image_url IS NULL OR image_url = '';
```

## Étape 4 : API REST (FastAPI)

```python
# main.py
from fastapi import FastAPI, HTTPException
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, sessionmaker

app = FastAPI()
DATABASE_URL = "postgresql://user:password@localhost/entrepot"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)

@app.get("/products/{product_id}")
def get_product(product_id: str):
    with SessionLocal() as db:
        product = db.query(Product).filter(Product.product_id == product_id).first()
        if not product:
            raise HTTPException(status_code=404, detail="Produit non trouvé")
        return product

@app.get("/cases/{case_id}")
def get_case_content(case_id: str):
    with SessionLocal() as db:
        assignments = db.query(Product).join(Assignment)\
            .filter(Assignment.case_id == case_id)\
            .filter(Assignment.status == 'active').all()
        return {"case_id": case_id, "products": assignments}

@app.post("/assign/{product_id}/{case_id}")
def assign_product(product_id: str, case_id: str):
    with SessionLocal() as db:
        # Déplacer ancien emplacement
        old_assignment = db.query(Assignment)\
            .filter(Assignment.product_id == product_id)\
            .filter(Assignment.status == 'active').first()
        
        if old_assignment:
            old_assignment.status = 'moved'
            old_assignment.removed_at = datetime.now()
        
        # Créer nouvelle assignation
        new_assignment = Assignment(product_id=product_id, case_id=case_id)
        db.add(new_assignment)
        db.commit()
        
        return {"status": "OK", "product_id": product_id, "case_id": case_id}
```

## Étape 5 : Tests

```bash
# Installez les dépendances
pip install sqlalchemy psycopg2-binary fastapi uvicorn

# Testez la migration
python scripts/db_migration.py

# Lancez l'API
uvicorn main:app --reload
```

## Notes Importantes

1. **Sauvegarde** : Faire un backup avant migration
2. **Encodage** : Assurer que la DB est en UTF-8
3. **Contraintes** : `product_id` et `case_id` sont uniques
4. **Historique** : `assignments` garde trace des mouvements
5. **Performance** : Ajouter des indices après migration

## Prochaine Phase

Une fois la DB en place :
- Développer interface QR scanner
- Implémenter Arduino LED feedback
- Tester le système complet
