# Système de Gestion d'Entrepôt Intelligent (Industrie 4.0)
## Version 2.0 : Architecture Sans Fil & NoSQL Orientée Performance

Ce projet implémente un système complet d'assistance au tri logistique en entrepôt. Il s'appuie sur une double assistance : visuelle sur écran (tablette opérateur) et lumineuse sur étagère (Put-to-Light et Pick-to-Light).

Cette version 2.0 élimine toute liaison filaire entre l'opérateur et la zone de stockage grâce à un pilotage sans fil en Wi-Fi, et remplace le stockage rigide SQL par une base NoSQL flexible sous MongoDB.

---

## 🎯 Architecture du Système v2.0

```text
[ Tablette Opérateur (Frontend Next.js 16 / React 19) ]
                    │
                    ▼ (Requêtes REST API)
  [ Backend centralisé (FastAPI / Python) ] <───> [ Base MongoDB (NoSQL) ]
                    │
                    ▼ (Commandes Wi-Fi / Requêtes HTTP GET)
[ Microcontrôleur ESP32 (Serveur Web WebServer) ] ───> [ Ruban LED Adressable (WS2812B) ]
```

### 1. Stockage NoSQL Flexible (MongoDB)
* **Pourquoi ?** Les 3 types de produits gérés (ordinateurs, smartphones, montres) possèdent des spécifications techniques (`details`) totalement hétérogènes. Une base SQL imposerait des tables de jointure complexes ou des colonnes vides.
* **Solution :** Les produits sont stockés sous forme de documents JSON flexibles. Le champ `details` est conservé sous forme de liste de chaînes de caractères propre à chaque catégorie, directement exploitable par le frontend.

### 2. Pilotage Sans Fil (ESP32 Wi-Fi)
* **Pourquoi ?** L'Arduino Uno classique impose une liaison série par câble USB au PC, ce qui est incompatible avec la mobilité d'un opérateur équipé d'une tablette.
* **Solution :** Une carte ESP32 se connecte au réseau Wi-Fi local et héberge un serveur web HTTP léger. Le backend FastAPI envoie ses commandes lumineuses sous forme de requêtes HTTP GET sans fil (ex: `http://192.168.1.50/allumer?case=A2&color=blue&action=on`).

### 3. Centralisation Backend (FastAPI)
* **Pourquoi ?** Pour servir de chef d'orchestre entre l'interface Next.js, la base MongoDB, et les requêtes HTTP vers l'ESP32.
* **Solution :** L'API FastAPI centralise toute la logique métier. Le pont MQTT local (Mosquitto) a été supprimé pour simplifier l'infrastructure et réduire le temps de latence.

---

## 📁 Structure du Projet

```text
industrie/
├── data/
│   ├── raw/                          # Données brutes Flipkart
│   ├── processed/                    # Données Flipkart traitées
│   └── flipkart_310_mix_with_ids.csv # Dataset source des 310 articles
├── docs/
│   ├── guide_technique.tex           # Guide technique (source LaTeX)
│   └── guide_technique.pdf           # Guide technique compilé
├── scripts/
│   ├── annotate_ids.py               # Annotation et génération d'IDs produits
│   ├── build_mix_dataset.py          # Construction du dataset mixte 310 articles
│   ├── extract_image_urls.py         # Extraction des URLs d'images Flipkart
│   ├── mongo_migration.py            # Importation & nettoyage vers MongoDB
│   ├── scrape_flipkart_images.py     # Scraping des images Flipkart
│   ├── sqlite_migration.py           # (Archivé) Migration SQL ancienne version
│   ├── topics.py                     # (Archivé) Ancien script MQTT de topics
│   ├── mqtt_bridge.py                # (Archivé) Ancien pont MQTT
│   ├── verify_db.py                  # Diagnostic et validation MongoDB
│   ├── warehouse_api.py              # API REST backend FastAPI (principal)
│   └── esp32_firmware/
│       └── esp32_firmware.ino        # Code source C++ (Arduino) pour l'ESP32
├── smart-warehouse-dashboard/        # Application frontend Next.js (Tailwind & Shadcn)
│   ├── app/
│   │   ├── globals.css               # Design system : variables CSS, thème dark, animations
│   │   ├── layout.tsx                # Layout racine avec ThemeProvider
│   │   └── page.tsx                  # Page principale (tabs Pick / Put / Config)
│   ├── components/
│   │   ├── ui/                       # Composants Shadcn/UI (Button, Card, Badge…)
│   │   └── warehouse/
│   │       ├── sidebar.tsx           # Barre latérale : statut hardware, scanner QR
│   │       ├── pick-to-light-mode.tsx # Mode Récupération (LED blanche clignotante)
│   │       ├── put-to-light-mode.tsx  # Mode Rangement (LED bleue fixe)
│   │       └── config-panel.tsx      # Panneau de configuration ESP32 dynamique
│   ├── lib/
│   │   └── warehouse-data.ts         # Fonctions fetch() & utilitaires (formatPrice, rotation…)
│   ├── hooks/                        # Hooks React personnalisés
│   ├── public/                       # Assets statiques
│   └── package.json                  # Dépendances Node.js
├── .env                              # Configuration du projet (variables d'environnement)
├── flipkart_smart_watch.csv          # Dataset source montres connectées
├── start.bat / stop.bat              # Lancement / Arrêt rapide (Windows CMD)
├── start.ps1 / stop.ps1              # Lancement / Arrêt (Windows PowerShell)
├── start.sh / stop.sh                # Lancement / Arrêt (Linux / WSL / macOS)
├── DATABASE_MIGRATION_GUIDE.md       # Guide SQL → NoSQL (MongoDB)
└── README.md                         # Ce fichier
```

---

## 🔧 Spécifications Fonctionnelles des Modes

### 1. Mode Rangement (Put-to-Light)
1. L'opérateur sélectionne ou scanne un produit sur sa tablette (dropdown ou QR code).
2. Le frontend Next.js appelle l'API FastAPI : `POST /products/{product_id}/activate?mode=put`.
3. Le backend interroge MongoDB, détermine la case affectée à l'article (ex: `B1`) et envoie une requête HTTP asynchrone à l'ESP32 : `GET http://192.168.1.50/allumer?case=B1&color=blue&action=on`.
4. La LED physique correspondant à la case s'allume en **Bleu Fixe** pour guider l'opérateur.
5. L'interface affiche la fiche produit complète (image, prix, marque, rotation ABC, QR code de test).

### 2. Mode Récupération (Pick-to-Light)
1. L'opérateur sélectionne une commande à préparer.
2. L'écran affiche en grand le repère visuel numérique (l'image du produit issue de `image_url` stockée en base).
3. Le frontend Next.js appelle l'API FastAPI : `POST /products/{product_id}/activate?mode=pick`.
4. Le backend envoie une requête HTTP asynchrone à l'ESP32 : `GET http://192.168.1.50/allumer?case=B1&color=white&action=blink`.
5. La LED physique correspondant à la case se met à **Clignoter en Blanc** pour désigner le bac cible.

> [!TIP]
> **Extinction automatique :** Pour économiser l'énergie et éviter les conflits d'attention, l'ESP32 éteint automatiquement la LED active après **15 secondes** (TTL).

### 3. Scanner QR Code (Sidebar)
La barre latérale propose deux méthodes de scan :
* **Saisie manuelle :** L'opérateur entre l'ID produit (ex: `laptop_001`) dans le champ texte et valide.
* **Scan caméra :** En cliquant sur l'icône 📷, la bibliothèque `html5-qrcode` active la webcam/caméra pour lire un QR Code en temps réel. La sélection du produit correspondant est automatiquement propagée aux modes Pick et Put.

### 4. Panneau de Configuration (Config)
Le troisième onglet de l'interface permet de modifier à chaud, sans redémarrer le serveur :
* **L'adresse IP de l'ESP32** (ex: `192.168.1.50`)
* **Le mode simulation (`MOCK_ESP32`)** — active/désactive les requêtes réelles vers le microcontrôleur

La configuration est sauvegardée dans la collection `config` de MongoDB et lue dynamiquement à chaque appel API.

---

## 🚀 Guide de Démarrage Rapide

Vous pouvez démarrer l'ensemble du projet de deux manières : via **Docker Compose** (tout conteneurisé, sans installation locale) ou via le script **Windows `start.bat`** (exécution locale).

---

### Option A : Lancement via Docker Compose (Recommandé & Multi-plateforme)

Cette méthode ne nécessite aucune installation locale de Python ou Node.js. Seul Docker Desktop est requis.

1. **Assurez-vous que Docker Desktop est démarré.**
2. **Lancez tous les services en arrière-plan :**
   ```bash
   docker compose up --build -d
   ```
3. **Accédez aux services :**
   * **Dashboard Frontend** : [http://localhost:3000](http://localhost:3000)
   * **API Backend (FastAPI)** : [http://localhost:8000/health](http://localhost:8000/health)
   * **Documentation Swagger API** : [http://localhost:8000/docs](http://localhost:8000/docs)
4. **Pour arrêter le projet compose :**
   ```bash
   docker compose down
   ```

---

### Option B : Lancement Local (Windows `start.bat`)

Cette méthode exécute MongoDB sous Docker (recommandé), et lance l'API backend et le dashboard frontend directement sur votre machine locale dans deux fenêtres de terminal séparées pour une visibilité totale.

#### Prérequis
1. **Python 3.12+**
2. **Node.js 18+**
3. **Docker Desktop** (recommandé pour MongoDB)

#### Étape 1 : Fichier de configuration `.env`
Créez ou vérifiez le fichier `.env` à la racine :
```env
MONGODB_URI=mongodb://localhost:27017/
DB_NAME=smart_warehouse
ESP32_IP=192.168.1.50
MOCK_ESP32=True
```
*Laissez `MOCK_ESP32=True` si vous n'avez pas de contrôleur ESP32 physique connecté au réseau.*

#### Étape 2 : Lancement automatique
Double-cliquez sur `start.bat` ou lancez-le dans votre invite de commandes :
```powershell
.\start.bat
```
*Le script se chargera de :*
* Créer l'environnement virtuel Python `.venv` s'il est absent.
* Installer/Mettre à jour les dépendances Python (`fastapi`, `uvicorn`, `pymongo`, `pandas`, `requests`).
* Démarrer le conteneur Docker MongoDB s'il n'est pas déjà actif.
* Migrer et charger les 310 produits et les cases de stockage dans la base MongoDB.
* Installer les dépendances du frontend Next.js (`npm install`) si nécessaire.
* Démarrer l'API et le Dashboard dans deux fenêtres distinctes.

#### Étape 3 : Arrêt des services
Pour fermer proprement l'API FastAPI et le Dashboard Next.js, fermez simplement leurs terminaux ou exécutez :
```powershell
.\stop.bat
```


---

## 🌐 Référence API Backend (FastAPI v2.0)

L'API complète est auto-documentée et accessible via Swagger UI sur [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

### Endpoints Système

| Méthode | Endpoint | Description |
|---------|----------|-------------|
| `GET` | `/health` | État de santé : connexion MongoDB + config ESP32 |
| `GET` | `/hardware/status` | Statut du contrôleur ESP32 (mode mock ou réel) |
| `GET` | `/config` | Lecture de la configuration système (IP, mock) |
| `POST` | `/config` | Mise à jour dynamique de la configuration |

### Endpoints Produits

| Méthode | Endpoint | Description |
|---------|----------|-------------|
| `GET` | `/products` | Liste tous les produits (filtres: `type`, `case_id`) |
| `GET` | `/products/{product_id}` | Détail d'un produit par ID |
| `GET` | `/search?q={query}` | Recherche textuelle (nom, marque, type) |
| `POST` | `/products/{product_id}/activate?mode={put\|pick}` | Active la LED ESP32 pour ce produit |

### Endpoints Cases & Assignations

| Méthode | Endpoint | Description |
|---------|----------|-------------|
| `GET` | `/cases` | Liste toutes les cases (A1–C3) avec statut d'occupation |
| `GET` | `/cases/{case_id}` | Détail d'une case |
| `GET` | `/cases/{case_id}/products` | Produits dans une case |
| `POST` | `/assign` | Assigne un produit à une case `{ product_id, case_id }` |

### Comportement de la LED (ESP32)

| Mode | Couleur | Action | Cas d'usage |
|------|---------|--------|-------------|
| `put` | Bleu | Fixe (`on`) | Rangement d'un article entrant |
| `pick` | Blanc | Clignotant (`blink`) | Prélèvement pour une commande |

---

## 🏗️ Stack Technique

### Frontend
| Technologie | Version | Rôle |
|-------------|---------|------|
| **Next.js** | 16.2.6 | Framework React (App Router) |
| **React** | 19 | Bibliothèque UI |
| **TypeScript** | 5.7.3 | Typage statique |
| **TailwindCSS** | 4.2 | Styles utilitaires |
| **Shadcn/UI + Radix** | — | Composants accessibles |
| **Lucide React** | 0.564 | Icônes |
| **html5-qrcode** | 2.3.8 | Scan QR Code par caméra |
| **Recharts** | 2.15 | Graphiques (si activés) |

### Backend
| Technologie | Version | Rôle |
|-------------|---------|------|
| **Python** | 3.12+ | Langage backend |
| **FastAPI** | — | Framework API REST |
| **Uvicorn** | — | Serveur ASGI |
| **PyMongo** | — | Driver MongoDB |
| **Pydantic** | — | Validation des schémas |
| **Requests** | — | Appels HTTP vers l'ESP32 |

### Infrastructure
| Composant | Détail |
|-----------|--------|
| **MongoDB** | Base NoSQL (Docker ou local) |
| **ESP32** | Microcontrôleur Wi-Fi + LED WS2812B |
| **Docker** | Conteneur MongoDB recommandé |

---

## 🏷️ Classification ABC des Produits

Le système implémente un classement **ABC** basé sur le **volume de ventes** (champ `num_ratings`) :

| Classe | Case | Couleur LED | Description |
|--------|------|-------------|-------------|
| **A** (Top vendus) | Rangée A (A1, A2, A3) | 🟢 Vert | Rotation forte — accès prioritaire |
| **B** (Moyenne) | Rangée B (B1, B2, B3) | 🔵 Bleu | Rotation moyenne |
| **C** (Moins vendus) | Rangée C (C1, C2, C3) | ⚫ Gris | Faible rotation |

Les **colonnes** correspondent aux types de produits :
* **Colonne 1** → Laptops
* **Colonne 2** → Smartphones
* **Colonne 3** → Montres connectées

---

## 🛠️ Diagnostics & Vérifications Manuelles

### 1. Vérification de la Base NoSQL
Vous pouvez exécuter le script de diagnostic pour vérifier que les documents ont été correctement importés dans MongoDB :
```powershell
.\.venv\Scripts\python.exe scripts\verify_db.py
```
*Le script doit afficher un rapport indiquant l'importation de 297 produits, 9 cases et 297 assignations.*

### 2. Test direct de l'activation des LED
Vous pouvez simuler l'envoi d'une commande d'allumage sans passer par l'interface web :

* **Pour le Rangement (Bleu fixe) :**
  ```powershell
  .\.venv\Scripts\python.exe -c "import requests; print(requests.post('http://127.0.0.1:8000/products/laptop_001/activate?mode=put').json())"
  ```
* **Pour la Récupération (Blanc clignotant) :**
  ```powershell
  .\.venv\Scripts\python.exe -c "import requests; print(requests.post('http://127.0.0.1:8000/products/laptop_001/activate?mode=pick').json())"
  ```

### 3. Recherche de produits
```powershell
curl http://127.0.0.1:8000/search?q=HP
```

### 4. Mise à jour de la configuration ESP32 à chaud
```powershell
curl -X POST http://127.0.0.1:8000/config `
  -H "Content-Type: application/json" `
  -d '{"esp32_ip": "192.168.1.100", "mock_esp32": false}'
```

---

## 🎛️ Firmware ESP32 (WS2812B)

Le code C++ de l'ESP32 est stocké dans [esp32_firmware.ino](file:///c:/Users/riyad/OneDrive/Desktop/industrie/scripts/esp32_firmware/esp32_firmware.ino).
* Il utilise une boucle de contrôle **non-bloquante** (basée sur `millis()`) pour faire clignoter la LED de la case sélectionnée sans geler les requêtes HTTP entrantes.
* Il implémente un mapping direct entre les cases logiques `A1-C3` et le câblage du ruban LED (indices 0 à 8) :
  * **A1** (Laptop fort) → Index 0 | **A2** (Phone fort) → Index 1 | **A3** (Watch fort) → Index 2
  * **B1** (Laptop moyen) → Index 3 | **B2** (Phone moyen) → Index 4 | **B3** (Watch moyen) → Index 5
  * **C1** (Laptop faible) → Index 6 | **C2** (Phone faible) → Index 7 | **C3** (Watch faible) → Index 8
* Le TTL automatique éteint la LED après **15 secondes** pour éviter les conflits visuels.

---

## 📚 Documentation Complémentaire

| Fichier | Contenu |
|---------|---------|
| [DEMO_GUIDE.md](file:///c:/Users/riyad/OneDrive/Desktop/industrie/DEMO_GUIDE.md) | **Scénario pas-à-pas pour réaliser une démonstration (démo) du système** |
| [DATABASE_MIGRATION_GUIDE.md](file:///c:/Users/riyad/OneDrive/Desktop/industrie/DATABASE_MIGRATION_GUIDE.md) | Comparatif SQL vs NoSQL, schémas de collections, requêtes PyMongo équivalentes, indexation |
| [docs/guide_technique.pdf](file:///c:/Users/riyad/OneDrive/Desktop/industrie/docs/guide_technique.pdf) | Guide technique complet (LaTeX compilé) |
| [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) | Swagger UI — documentation interactive de l'API (en ligne) |