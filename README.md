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

### Phase 3 : Communication MQTT + Arduino/LED (🔄 En cours)

1. **MQTT (Mosquitto local)** : topics définis dans `scripts/topics.py`
2. **Bridge logiciel** : `scripts/mqtt_bridge.py` relie le scan produit aux commandes LED
3. **Interface utilisateur** : saisie manuelle du `product_id` (simulation de scan QR)
4. **Arduino/ESP32** : à brancher sur les topics `cases/<id>/cmd` et `cases/<id>/state`

## 🔌 Lien front-end / back-end / MQTT

- Le front-end `smart-warehouse-dashboard` charge les produits via l'API FastAPI (`GET /products`).
- Les composants `PutToLightMode` et `PickToLightMode` affichent le `case_id` réel depuis SQLite.
- La saisie manuelle du `product_id` se fait dans la sidebar (ex. `laptop_001`).
- Le bridge MQTT écoute `industrie/warehouse/scanner/event`, interroge l'API, puis publie sur `industrie/warehouse/cases/<case_id>/cmd`.
- Le front-end n'envoie pas encore directement les messages MQTT (tests via `mqtt_test_publish.py` ou Mosquitto).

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
│   ├── warehouse_api.py          # API backend FastAPI
│   ├── topics.py                 # Convention des topics MQTT
│   ├── mqtt_bridge.py            # Pont MQTT (scan → API → LED)
│   └── mqtt_test_publish.py      # Test de publication MQTT
├── smart-warehouse-dashboard/    # Front-end Next.js
├── start.sh                      # Démarre tout (Git Bash / Linux / macOS)
├── stop.sh                       # Arrête les services (start.sh)
├── start.ps1                     # Démarre tout (PowerShell)
├── stop.ps1                      # Arrête les services (start.ps1)
├── start.bat                     # Démarre tout (Windows, sans changer ExecutionPolicy)
├── stop.bat                      # Arrête les services (start.bat)
├── test_scan.json                # Exemple de payload MQTT (tests)
├── logs/                         # Logs générés par les scripts de démarrage
├── .run/                         # PIDs des processus en cours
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

### Phase 3 : Interface & Arduino (EN COURS)
- [x] Interface web Next.js (saisie manuelle `product_id`)
- [x] Topics MQTT + bridge logiciel
- [x] Tests Mosquitto locaux
- [ ] Lier le front-end directement à MQTT (`scanner/event`)
- [ ] Firmware Arduino/ESP32 (LED + remontée `state`)
- [ ] Tests E2E complets (saisie → LED physique)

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
| `topics.py` | Définit les topics MQTT | — | Noms de topics standardisés |
| `mqtt_bridge.py` | Relie scan MQTT → API → LED | `scanner/event` | `cases/<id>/cmd` |
| `mqtt_test_publish.py` | Publie un scan test MQTT | `product_id`, `mode` | Message sur `scanner/event` |
| `start.sh` / `stop.sh` | Démarre / arrête tout (Bash) | — | API + bridge + dashboard |
| `start.ps1` / `stop.ps1` | Démarre / arrête tout (PowerShell) | — | API + bridge + dashboard |
| `start.bat` / `stop.bat` | Démarre / arrête tout (Windows CMD) | — | Contourne `PSSecurityException` |

## 🔧 Configuration technique

- **Python** : 3.13+ (venv dans `.venv/`)
- **Node.js** : 18+ (pour le front-end Next.js)
- **Mosquitto** : broker MQTT local sur `127.0.0.1:1883`
- **Packages Python** : pandas, requests, fastapi, uvicorn, paho-mqtt
- **Base de données** : SQLite local (`data/flipkart_inventory.sqlite`)
- **API** : FastAPI sur `http://127.0.0.1:8000`
- **Front-end** : Next.js sur `http://localhost:3000`

## 🚀 Guide de démarrage — lancer toute l'application

### Prérequis

1. **Python** avec l'environnement virtuel du projet
2. **Node.js** + npm (pour le dashboard)
3. **Mosquitto** installé et démarré sur le PC
4. **PowerShell** (un terminal par service)

Chemin du projet (adapter si besoin) :

```text
C:\Users\Lenovo\OneDrive\Bureau\industrie
```

---

### Étape 0 — Installation (première fois uniquement)

#### Python

```powershell
cd "C:\Users\Lenovo\OneDrive\Bureau\industrie"

# Créer le venv si absent
python -m venv .venv

# Installer les dépendances backend + MQTT
.\.venv\Scripts\python.exe -m pip install pandas requests fastapi uvicorn paho-mqtt

# Créer la base SQLite (si elle n'existe pas encore)
.\.venv\Scripts\python.exe scripts\sqlite_migration.py
```

#### Front-end Next.js

```powershell
cd "C:\Users\Lenovo\OneDrive\Bureau\industrie\smart-warehouse-dashboard"
npm.cmd install
```

> **PowerShell Windows** : si `npm install` affiche une erreur `PSSecurityException`, utilise `npm.cmd` à la place de `npm` (même chose pour `npm.cmd run dev`).

#### Configuration front-end (optionnel)

Créer `smart-warehouse-dashboard/.env.local` :

```env
NEXT_PUBLIC_API_BASE=http://127.0.0.1:8000
```

Si ce fichier n'existe pas, l'API locale `http://127.0.0.1:8000` est utilisée par défaut.

---

### Démarrage rapide — une seule commande (recommandé)

Les scripts `start.*` lancent automatiquement **API + bridge MQTT + dashboard**.

| Méthode | Commande | Quand l'utiliser |
|---------|----------|------------------|
| **Windows CMD** (le plus simple) | `start.bat` | PowerShell bloque les scripts |
| PowerShell (avec bypass) | `powershell -ExecutionPolicy Bypass -File .\start.ps1` | Si `.\start.ps1` est refusé |
| PowerShell (si autorisé) | `.\start.ps1` | Après `Set-ExecutionPolicy RemoteSigned` |
| Git Bash / WSL | `./start.sh` | Linux-like sur Windows |
| Arrêt (CMD) | `stop.bat` | — |
| Arrêt (PowerShell) | `powershell -ExecutionPolicy Bypass -File .\stop.ps1` | — |

#### Exemple Windows (recommandé sur ton PC)

```powershell
cd "C:\Users\Lenovo\OneDrive\Bureau\industrie"
start.bat
```

Arrêter :

```powershell
stop.bat
```

#### Ce qui démarre

| Service | URL | Fichier log |
|---------|-----|-------------|
| API FastAPI | http://127.0.0.1:8000/health | `logs/api.log` |
| Bridge MQTT | Mosquitto `127.0.0.1:1883` | `logs/bridge.log` |
| Dashboard | http://localhost:3000 | `logs/frontend.log` |

Les PIDs sont enregistrés dans `.run/pids`.

> **Mosquitto** doit déjà être démarré (service Windows). Les scripts ne lancent pas le broker.

#### Erreur `PSSecurityException` sur `.\start.ps1`

Windows bloque l'exécution des fichiers `.ps1` par défaut. **3 solutions** :

1. **Utiliser `start.bat`** (recommandé, aucune config) :
   ```powershell
   start.bat
   ```

2. **Bypass ponctuel** (principale) :
   ```powershell
   powershell -ExecutionPolicy Bypass -File .\start.ps1
   ```

3. **Autoriser une fois pour ton utilisateur** (PowerShell admin optionnel) :
   ```powershell
   Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
   ```
   Puis `.\start.ps1` fonctionnera directement.

Même logique pour `npm` : préférer `npm.cmd` si `npm` est bloqué.

---

### Étape 1 — Lancer les services manuellement (alternative)

Ouvre **4 terminaux PowerShell séparés** et laisse chacun tourner.

#### Terminal 1 — API FastAPI (backend + base de données)

```powershell
cd "C:\Users\Lenovo\OneDrive\Bureau\industrie"
.\.venv\Scripts\uvicorn.exe scripts.warehouse_api:app --reload
```

Vérification :

```powershell
curl http://127.0.0.1:8000/health
curl http://127.0.0.1:8000/products/laptop_001
```

Résultat attendu pour `laptop_001` : `"case_id":"B1"`.

#### Terminal 2 — Bridge MQTT (logiciel ↔ physique)

```powershell
cd "C:\Users\Lenovo\OneDrive\Bureau\industrie"
python scripts\mqtt_bridge.py
```

Messages attendus (une seule fois, sans boucle) :

```text
[BRIDGE] Pret. CTRL+C pour arreter.
[MQTT] Connecte a 127.0.0.1:1883
[MQTT] Abonne a: industrie/warehouse/scanner/event
```

#### Terminal 3 — Front-end (dashboard)

```powershell
cd "C:\Users\Lenovo\OneDrive\Bureau\industrie\smart-warehouse-dashboard"
npm.cmd run dev
```

Ouvre ensuite dans le navigateur : **http://localhost:3000**

#### Terminal 4 — Mosquitto (tests MQTT, optionnel)

Pour observer les commandes LED envoyées aux cases :

```powershell
cd "C:\Program Files\mosquitto"
.\mosquitto_sub.exe -h 127.0.0.1 -p 1883 -t "industrie/warehouse/cases/+/cmd" -v
```

> `mosquitto_sub` reste en attente tant qu'aucun message n'est publié : c'est normal.

---

### Étape 2 — Utiliser le dashboard

1. Ouvre **http://localhost:3000**
2. Le mode par défaut est **Pick-to-Light** (récupération de pièces)
3. Dans la sidebar, saisis un `product_id` réel (ex. `laptop_001`) — pas de vrai scan QR
4. Clique sur **Scan Product** ou choisis un produit dans la liste déroulante
5. Vérifie que la **case affichée** correspond à la base (ex. `laptop_001` → `B1`)

Exemples réels en base :

| product_id   | case_id |
|--------------|---------|
| `laptop_001` | `B1`    |
| `phone_002`  | `A1`    |
| `watch_003`  | `C1`    |

---

### Étape 3 — Tester le flux MQTT (scan → bridge → LED)

Dans un **nouveau terminal** (avec API + bridge déjà actifs) :

```powershell
cd "C:\Users\Lenovo\OneDrive\Bureau\industrie"
python scripts\mqtt_test_publish.py laptop_001 pick_to_light
```

Résultat attendu :

- **Bridge** : `[ROUTE] product_id=laptop_001 ... -> case=B1 ...`
- **mosquitto_sub** : message JSON sur `industrie/warehouse/cases/B1/cmd`

Test put-to-light (optionnel) :

```powershell
python scripts\mqtt_test_publish.py laptop_001 put_to_light
```

Alternative Mosquitto (guillemets simples) :

```powershell
cd "C:\Program Files\mosquitto"
.\mosquitto_pub.exe -h 127.0.0.1 -p 1883 -t "industrie/warehouse/scanner/event" -m '{"product_id":"laptop_001","mode":"pick_to_light"}'
```

---

### Schéma global

```text
Dashboard (localhost:3000)
    │  GET /products, GET /products/{id}
    ▼
API FastAPI (127.0.0.1:8000)
    │  lit/écrit
    ▼
SQLite (flipkart_inventory.sqlite)

Test scan MQTT (mqtt_test_publish.py)
    │  publie scanner/event
    ▼
Bridge MQTT (mqtt_bridge.py)
    │  GET /products/{id} → case_id
    │  publie cases/<case_id>/cmd
    ▼
Mosquitto (127.0.0.1:1883)
    │
    ▼
Arduino/ESP32 (à venir)
```

---

### Dépannage rapide

| Problème | Cause probable | Solution |
|----------|----------------|----------|
| `uvicorn` introuvable | Pas installé dans `.venv` | `.\.venv\Scripts\python.exe -m pip install uvicorn fastapi` |
| Base introuvable | SQLite non créée | `.\.venv\Scripts\python.exe scripts\sqlite_migration.py` |
| `mosquitto_sub` introuvable | Pas dans le PATH | Utiliser `C:\Program Files\mosquitto\mosquitto_sub.exe` |
| JSON invalide dans le bridge | Guillemets PowerShell | Utiliser `mqtt_test_publish.py` ou `-m '{"product_id":"..."}'` |
| Bridge reconnecte en boucle | Plusieurs bridges lancés | `Ctrl+C` partout, relancer un seul bridge |
| Front vide / erreur API | API non démarrée | Lancer le Terminal 1 avant le dashboard |
| `npm` bloqué par PowerShell | Politique d'exécution | Utiliser `npm.cmd` ou `start.bat` |
| `.\start.ps1` bloqué (`PSSecurityException`) | Scripts PowerShell désactivés | Utiliser `start.bat` ou `-ExecutionPolicy Bypass` |
| `Services déjà lancés` | Script relancé sans arrêt | `stop.bat` puis `start.bat` |

---

### Arrêter l'application

**Avec les scripts :**

```powershell
stop.bat
```

**Manuellement :** `Ctrl + C` dans chaque terminal actif.

Ordre conseillé : front-end → bridge → API → mosquitto_sub

## 📋 Historique des mises à jour

**v1.3** (14/06/2026)
- ✅ Scripts `start.sh`, `start.ps1`, `start.bat` (+ `stop.*`)
- ✅ Contournement `PSSecurityException` documenté (`start.bat`)
- ✅ Mode Pick-to-Light par défaut dans le dashboard

**v1.2** (14/06/2026)
- ✅ Guide de démarrage complet (API + MQTT + front-end)
- ✅ Scripts MQTT (`topics.py`, `mqtt_bridge.py`, `mqtt_test_publish.py`)
- ✅ Documentation des tests Mosquitto et dépannage

**v1.1** (06/2026)
- ✅ Base SQLite + API FastAPI opérationnelles
- ✅ Dashboard Next.js connecté à l'API
- ✅ Communication MQTT locale via Mosquitto

**v1.0** (23/05/2026)
- ✅ Dataset mélangé (310 articles)
- ✅ Extraction URLs images
- ✅ Système d'assignation case (A-C, 1-3)
- ✅ Organisation du dossier