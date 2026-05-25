# Système de Gestion d'Entrepôt Intelligent avec Flipkart

## 📋 Vue d'ensemble

Ce projet implémente un système complet de gestion d'articles en entrepôt utilisant des données Flipkart (laptops, téléphones, montres intelligentes) avec identification par QR code et LED feedback en temps réel.

## 🎯 Architecture du système

### Phase 1 : Préparation des données (✅ Complétée)

1. **Collecte des données sources**
   - `flipkart_laptops.csv` : 414 articles laptops
   - `flipkart_mobiles.csv` : 504 articles téléphones
   - `flipkart_smart_watch.csv` : 318 articles montres

2. **Création du dataset mixte (310 articles)**
   - Mélange aléatoire : 108 laptops, 124 téléphones, 78 montres
   - Séparation des ratings et reviews
   - Extraction des URLs d'images depuis Flipkart

3. **Système de classification et d'assignation**
   - **Product ID** : `laptop_001`, `phone_042`, `watch_007`
   - **Case ID** : Identification des boîtes (A1-C3)
   
#### Logique de Case ID

| Case | Laptops | Phones | Watches |
|------|---------|--------|---------|
| **A** | Top vendus | Top vendus | Top vendus |
| **B** | Moyenne | Moyenne | Moyenne |
| **C** | Moins vendus | Moins vendus | Moins vendus |

**Colonne par type :**
- Colonne 1 : Laptops
- Colonne 2 : Téléphones
- Colonne 3 : Montres


### Phase 2 : Intégration Base de Données (✅ En cours)

1. **Migration SQLite**
   - Base SQLite créée : `data/flipkart_inventory.sqlite`
   - Données importées depuis : `data/flipkart_310_mix_with_ids.csv`
   - Tables créées : `products`, `cases`, `categories`, `assignments`
   - Produits importés : 297
   - Assignations créées : 297

2. **API backend**
   - Fichier API : `scripts/warehouse_api.py`
   - Framework : FastAPI
   - Front-end connecté : `smart-warehouse-dashboard` charge les produits via l'API
   - Configuration front-end : `NEXT_PUBLIC_API_BASE=http://127.0.0.1:8000`
   - Endpoints disponibles :
     - `GET /health`
     - `GET /products`
     - `GET /products/{product_id}`
     - `GET /cases`
     - `GET /cases/{case_id}`
     - `GET /cases/{case_id}/products`
     - `POST /assign`
     - `GET /search?q=...`

3. **Scripts de migration**
   - `scripts/sqlite_migration.py` : crée la DB SQLite et charge les données
   - `scripts/warehouse_api.py` : expose l’API de gestion des produits et des cases

### Phase 3 : Système Arduino/LED (🔄 À faire)

1. Interface utilisateur (QR scan / input texte)
2. Communication Arduino
3. Feedback LED en temps réel

## 🔌 Lien front-end / back-end

- Le front-end `smart-warehouse-dashboard` utilise maintenant l'API FastAPI pour charger les données produits.
- Les composants `PutToLightMode` et `PickToLightMode` consomment `GET /products`.
- Les identifiants utilisés sont `product_id` et `case_id` tels que stockés dans SQLite.

## 📌 Remarques importantes

- La base SQLite est locale et sert pour le développement rapide.
- Le backend expose les produits, les cases et les assignations directement à l'UI.
- Le prototype reste en mode développement avant d'intégrer le module Arduino.

## 📁 Structure du projet

```
industrie/
├── data/
│   ├── raw/              # Données brutes Flipkart
│   │   ├── flipkart_laptops.csv
│   │   ├── flipkart_mobiles.csv
│   │   └── flipkart_smart_watch.csv
│   ├── processed/        # Données traitées
│   │   ├── flipkart_310_mix.csv
│   │   ├── flipkart_310_mix_with_image_urls.csv
│   │   └── flipkart_310_mix_with_ids.csv
│   └── flipkart_inventory.sqlite  # Base SQLite
├── scripts/
│   ├── build_mix_dataset.py      # Mélange et préparation
│   ├── extract_image_urls.py     # Scraping Flipkart
│   ├── annotate_ids.py           # Assignation des IDs
│   ├── sqlite_migration.py       # Migration vers SQLite
│   └── warehouse_api.py          # API backend FastAPI
├── output/
│   └── (résultats d'exécution)
├── .venv/                        # Environnement Python
└── README.md                     # Ce fichier
```

## 🚀 Fichier de données final

### `flipkart_310_mix_with_ids.csv`

**Statut** : Disponible dans `data/` et utilisé pour la migration SQLite

Colonne | Description
--------|-------------------------------------------
`Name` | Nom du produit
`Brand` | Marque
`Selling Price` | Prix de vente
`MRP` | Prix recommandé
`Discount` | Remise en %
`Ratings` | Note moyenne (étoiles)
`No_of_ratings` | Nombre de ratings/reviews (texte brut)
`num_ratings` | Nombre de ratings (numériquement)
`num_reviews` | Nombre d'avis (numériquement)
`Details` | Spécifications techniques
`type` | Catégorie : `laptop`, `phone`, `watch`
`image_url` | Lien vers l'image Flipkart (partiellement rempli)
`product_id` | ID unique : `laptop_001`, `phone_042`, `watch_007`
`case_id` | ID de case : `A1`, `B2`, `C3`, etc.

### Exemple de row

```json
{
  "Name": "HP Pavilion Aero...",
  "Brand": "HP",
  "Selling Price": 69990,
  "MRP": 89992,
  "Discount": "22% off",
  "Ratings": 4.5,
  "No_of_ratings": "198 Ratings & 29 Reviews",
  "num_ratings": 198,
  "num_reviews": 29,
  "Details": "[...]",
  "type": "laptop",
  "image_url": "https://rukminim2.flixcart.com/image/300/300/...",
  "product_id": "laptop_001",
  "case_id": "B1"
}
```

## 🛠️ Prochaines étapes

### Phase 2 : Base de Données (EN COURS)
- [x] Schéma SQLite local créé
- [x] Tables : `products`, `cases`, `categories`, `assignments`
- [x] Migration des 297 produits dans SQLite
- [ ] Indices et requêtes optimisées
- [x] API REST FastAPI déployée
- [x] Liaison front-end Next.js avec l'API

### Phase 3 : Interface & Arduino
- [ ] Interface web React/Vue pour scan QR
- [ ] API Arduino pour LED feedback
- [ ] Tests d'illumination des cases
- [ ] Dashboard temps réel

### Phase 4 : Production
- [ ] Tests complets (E2E)
- [ ] Scalabilité de la DB
- [ ] Monitoring et alertes
- [ ] Documentation complète

## 📝 Scripts disponibles

| Script | Objectif | Entrée | Sortie |
|--------|----------|--------|--------|
| `build_mix_dataset.py` | Mélange 310 articles aléatoires | 3 CSV bruts | `flipkart_310_mix.csv` |
| `extract_image_urls.py` | Scrape URLs images Flipkart | `flipkart_310_mix.csv` | `flipkart_310_mix_with_image_urls.csv` |
| `annotate_ids.py` | Assigne `product_id` et `case_id` | Mix + images | `flipkart_310_mix_with_ids.csv` |
| `sqlite_migration.py` | Importe dans SQLite | `flipkart_310_mix_with_ids.csv` | `flipkart_inventory.sqlite` |
| `warehouse_api.py` | API REST backend | `flipkart_inventory.sqlite` | Service HTTP |

## 🔧 Configuration technique

- **Python** : 3.13.0
- **Packages** : pandas, requests, beautifulsoup4, urllib3, fastapi, uvicorn
- **Encoding** : UTF-8 (attention aux caractères spéciaux Flipkart)
- **Timeouts** : 5s connexion + 15s lecture
- **Retry** : 3 tentatives avec backoff exponentiel
- **Base de données** : SQLite local pour le développement
- **API** : FastAPI (Python)

## 💻 Commandes utiles

### Lancer la migration SQLite

```powershell
cd c:\Users\pc\Desktop\industrie
.\.venv\Scripts\python.exe scripts\sqlite_migration.py
```

### Lancer l'API backend

```powershell
cd c:\Users\pc\Desktop\industrie
.\.venv\Scripts\uvicorn scripts.warehouse_api:app --reload
```

### Tester l'API

```powershell
curl http://127.0.0.1:8000/health
curl http://127.0.0.1:8000/products
curl http://127.0.0.1:8000/products/laptop_001
curl http://127.0.0.1:8000/cases/A1/products
```

## 📋 Historique des mises à jour

**v1.0** (23/05/2026)
- ✅ Dataset mélangé (310 articles)
- ✅ Extraction URLs images
- ✅ Système d'assignation case (A-C, 1-3)
- ✅ Organisation du dossier
- 🔄 Phase DB : À commencer
