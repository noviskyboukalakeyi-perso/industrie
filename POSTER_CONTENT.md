# Contenu pour Poster Académique
## Système de Gestion d'Entrepôt Intelligent (Industrie 4.0)

Ce document rassemble et synthétise les données techniques du projet de façon concise, structurée et prête à l'intégration pour la création de votre poster A3. Toutes les comparaisons V1/V2 ont été retirées pour se concentrer uniquement sur le système final livré.

---

### 1. En-tête (Header)

* **Titre du Projet** : Système Logistique Intelligent de Guidage Lumineux
* **Sous-titre / Slogan** : Une architecture IoT sans fil & base NoSQL pour l'assistance au tri en temps réel (Put-to-Light & Pick-to-Light).
* **Membres de l'Équipe** :
  * BOUCKA BOUCKA Hufray Jurgen Stanley
  * BOUKALA KEYI MANDZALA Novisky
* **Classe** : 4 GESI G1
* **Encadrant** : M. TABAA
* **Institution** : Université / École d'Ingénieurs

---

### 2. Problématique (Problem Statement)

* **Le Défi Logistique** : Les opérateurs en entrepôt subissent des pertes de temps et des erreurs de tri lors du rangement (Put) ou de la préparation de commande (Pick) s'ils se fient uniquement à des bordereaux papier ou des écrans statiques.
* **Limites des Systèmes Traditionnels** :
  * **Mobilité réduite** : Les liaisons filaires (ex: USB série) bloquent les opérateurs et empêchent l'usage de terminaux mobiles.
  * **Rigidité des données** : Les bases de données relationnelles (SQL) gèrent très mal les catalogues hétérogènes (laptops, smartphones, montres connectées aux fiches techniques totalement différentes) sans créer de nombreuses colonnes vides ou des tables de jointures complexes et lentes.

---

### 3. Solution Proposée (Proposed Solution)

Un système complet d'aide au tri logistique doublement guidé :
* **Guidage Numérique (Visuel)** : Une interface web réactive (tablette opérateur) affiche la photo du produit, les spécifications techniques et sa localisation précise.
* **Guidage Lumineux (Physique)** : Un ruban LED adressable (WS2812B) s'allume instantanément à l'emplacement physique du bac cible pour guider l'œil de l'opérateur sans effort.
* **Objectifs principaux** : Zéro papier, réduction des erreurs de tri à moins de 0.1%, et temps de formation des nouveaux opérateurs divisé par 4.

---

### 4. Architecture du Système (System Architecture)

```
       [ Tablette Opérateur (Navigateur Web) ]
                         │
                         ▼ (Requêtes REST API)
     [ Serveur API Backend (FastAPI / Python) ]
                         │
        ┌────────────────┴────────────────┐
        ▼ (Requêtes NoSQL)                ▼ (Commandes HTTP Wi-Fi)
  [ MongoDB (NoSQL) ]              [ ESP32 (WebServer C++) ]
                                          │
                                          ▼ (GPIO Bus)
                                   [ Ruban LED WS2812B ]
```

* **Data Flow** :
  1. L'opérateur scanne le code d'un produit (via webcam ou saisie).
  2. Le frontend Next.js interroge le backend FastAPI.
  3. Le backend lit les caractéristiques et l'emplacement du produit dans MongoDB.
  4. Le backend envoie une commande HTTP sans fil (`GET /allumer?case=...`) à la carte ESP32.
  5. L'ESP32 illumine la LED de l'emplacement physique correspondant.

---

### 5. Stack Technique (Technical Stack)

* **Frontend** : Next.js 16.2 (App Router), React 19, TypeScript, TailwindCSS, bibliothèque de décodage `html5-qrcode` pour le scan vidéo.
* **Backend** : Python 3.12, FastAPI, Uvicorn, driver PyMongo.
* **Base de données** : MongoDB (Stockage flexible de documents JSON pour caractéristiques hétérogènes).
* **Hardware & Électronique** : Carte Microcontrôleur ESP32 (module Wi-Fi intégré, serveur Web léger C++), ruban de LED adressables WS2812B.
* **Déploiement / DevOps** : Docker & Docker Compose (orchestration globale des conteneurs MongoDB, API et Frontend).

---

### 6. Fonctionnalités Clés (Key Features)

* **Mode Rangement (Put-to-Light)** : LED s'allume en **Bleu Fixe** sur l'emplacement cible.
* **Mode Récupération (Pick-to-Light)** : LED s'allume en **Blanc Clignotant** pour désigner le produit à prélever, avec affichage du repère visuel (photo).
* **Classification Pareto / ABC** : Logique de rangement intelligente. Les articles à forte rotation (les plus vendus) sont placés sur la rangée supérieure (prioritaire, LED verte), les articles moyens au milieu (LED bleue), et les moins vendus en bas (LED grise).
* **Scan QR Code intégré** : Activation en un clic de la caméra/webcam de la tablette pour identifier instantanément les articles par leur code.
* **Configuration dynamique à chaud** : Changement de l'IP du contrôleur LED et activation/désactivation de la simulation d'un simple clic depuis l'interface d'administration.

---

### 7. Résultats & Démonstration (Results / Demonstration)

* **Robustesse Réseau** : La boucle de contrôle de l'ESP32 est non-bloquante (`millis()`), permettant de recevoir de nouvelles requêtes même pendant le clignotement.
* **Économie d'Énergie** : Extinction automatique de sécurité après **15 secondes** (TTL) pour préserver le ruban LED.
* **Flexibilité NoSQL** : Les produits (PC, téléphones, montres) possèdent des structures de documents différentes mais cohabitent de manière fluide et indexée au sein de la collection unique `products`.

---

### 8. Améliorations Futures (Future Improvements)

* **Zonage Multi-ESP32** : Permettre au backend de piloter plusieurs contrôleurs ESP32 simultanément pour gérer différentes allées de l'entrepôt.
* **Sécurisation des Accès** : Implémenter une authentification sécurisée (JSON Web Tokens) pour tracer les actions de chaque opérateur.
* **Impression d'étiquettes à la volée** : Ajouter un module d'impression thermique pour générer les QR codes physiques directement lors de la réception des marchandises.
