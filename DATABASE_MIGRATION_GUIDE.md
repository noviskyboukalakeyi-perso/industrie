# Guide : Migration & Requêtes NoSQL (MongoDB)

Ce document décrit le passage d'une structure SQL relationnelle rigide (tables séparées, clés étrangères et contraintes) à une architecture NoSQL orientée documents avec **MongoDB**, qui apporte flexibilité et rapidité de développement pour les produits aux caractéristiques hétérogènes.

---

## 📊 Comparaison de Modèles : SQL vs NoSQL

### Approche SQL (Ancienne)
* Une table `products` avec des colonnes figées (ex: `brand`, `selling_price`, `details` en format TEXT).
* Une table `cases` pour l'emplacement.
* Une table d'association/historique `assignments` avec clés étrangères vers `products` et `cases`.
* Les détails des produits (ex: RAM, Batterie, Étanchéité) sont stockés sous forme de texte brut ou nécessitent des tables de spécifications complexes avec clés étrangères, provoquant de nombreuses colonnes vides ou des jointures coûteuses.

### Approche NoSQL MongoDB (Nouvelle v2.0)
* Les collections principales sont `products`, `cases`, et `assignments`.
* Chaque produit est un **document indépendant (BSON/JSON)**. Les caractéristiques hétérogènes (`details`) sont stockées directement comme un tableau natif de chaînes de caractères (array) ou un sous-document.
* Aucun besoin de définir des colonnes fixes : si un smartphone a une spécification "4G LTE" et une montre a "Écran Tactile", MongoDB stocke les deux de façon native sans perturber la structure globale.

---

## 🗃️ Structure des Documents (Collections)

### 1. Collection `products`
```json
{
  "_id": {"$oid": "66782a1b913e2fca2b4c102a"},
  "product_id": "laptop_001",
  "name": "HP Pavilion Aero Ryzen 5 Hexa Core 5600U Thin and Light",
  "brand": "HP",
  "selling_price": 69990,
  "mrp": 89992,
  "discount": "22% off",
  "ratings": 4.5,
  "num_ratings": 198,
  "num_reviews": 29,
  "details": [
    "AMD Ryzen 5 Hexa Core Processor",
    "16 GB DDR4 RAM",
    "64 bit Windows 11 Operating System",
    "512 GB SSD",
    "33.78 cm (13.3 inches) Display",
    "1 Year Onsite Warranty"
  ],
  "type": "laptop",
  "image_url": "https://rukminim2.flixcart.com/image/...",
  "category_id": 1,
  "case_id": "B1"
}
```

### 2. Collection `cases`
```json
{
  "_id": {"$oid": "66782a1b913e2fca2b4c102b"},
  "case_id": "B1",
  "row_letter": "B",
  "column_num": 1,
  "is_occupied": true
}
```

### 3. Collection `assignments` (Log historique)
```json
{
  "_id": {"$oid": "66782a1b913e2fca2b4c102c"},
  "product_id": "laptop_001",
  "case_id": "B1",
  "assigned_at": "2026-06-23T22:15:00",
  "status": "active"
}
```

---

## 🐍 Requêtes Équivalentes : SQL vs PyMongo

Voici comment les requêtes SQL classiques du projet ont été traduites dans l'API backend FastAPI avec **PyMongo** :

### 1. Lister tous les produits d'un certain type
* **SQL :**
  ```sql
  SELECT * FROM products WHERE type = 'laptop';
  ```
* **PyMongo :**
  ```python
  products = db.products.find({"type": "laptop"})
  ```

### 2. Rechercher un produit par texte (Nom, Marque, Type)
* **SQL :**
  ```sql
  SELECT * FROM products 
  WHERE name LIKE '%HP%' OR brand LIKE '%HP%' OR type LIKE '%HP%';
  ```
* **PyMongo :**
  ```python
  regex = {"$regex": "HP", "$options": "i"} # "i" pour insensible à la casse
  products = db.products.find({
      "$or": [
          {"name": regex},
          {"brand": regex},
          {"type": regex}
      ]
  })
  ```

### 3. Compter dynamiquement si une case est occupée
* **SQL (Via jointure) :**
  ```sql
  SELECT COUNT(*) FROM products WHERE case_id = 'B1';
  ```
* **PyMongo :**
  ```python
  count = db.products.count_documents({"case_id": "B1"})
  is_occupied = count > 0
  ```

### 4. Assigner un produit à une nouvelle case
* **SQL :**
  ```sql
  UPDATE products SET case_id = 'B2' WHERE product_id = 'laptop_001';
  INSERT INTO assignments (product_id, case_id, assigned_at, status) 
  VALUES ('laptop_001', 'B2', datetime('now'), 'active');
  ```
* **PyMongo :**
  ```python
  db.products.update_one(
      {"product_id": "laptop_001"},
      {"$set": {"case_id": "B2"}}
  )
  db.assignments.insert_one({
      "product_id": "laptop_001",
      "case_id": "B2",
      "assigned_at": datetime.utcnow().isoformat(),
      "status": "active"
  })
  ```

---

## 🛠️ Indexation pour les performances

Pour garantir des lectures et recherches ultra-rapides en entrepôt industriel, les index MongoDB suivants sont créés automatiquement lors de la migration :

```python
# Index uniques de clé primaire logique
db.products.create_index('product_id', unique=True)
db.cases.create_index('case_id', unique=True)

# Index pour accélérer le filtrage et la recherche par case
db.products.create_index('case_id')
db.assignments.create_index('product_id')
db.assignments.create_index('case_id')
db.assignments.create_index('status')
```
