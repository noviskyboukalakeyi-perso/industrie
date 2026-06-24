# Guide de Démonstration (Demo Guide)
## Système de Gestion d'Entrepôt Intelligent v2.0 (Put-to-Light & Pick-to-Light)

Ce document fournit un scénario pas-à-pas pour réaliser une démonstration (démo) complète et fluide du système, que ce soit pour des tests internes, une présentation client ou une évaluation technique.

---

## 📋 Préparation & Prérequis

1. **Démarrer les services** : Choisissez l'une des méthodes suivantes :
   * **Via Docker Compose (Recommandé)** : `docker compose up --build -d`
   * **Via le script Windows local** : Double-cliquez sur `start.bat`
2. **Ouvrir les interfaces** :
   * Dashboard Utilisateur : [http://localhost:3000](http://localhost:3000)
   * Swagger Documentation API : [http://localhost:8000/docs](http://localhost:8000/docs)
3. **Activer le mode simulation** : Par défaut, le projet démarre avec `MOCK_ESP32=True`. Cela permet d'émuler l'ESP32 et son ruban LED directement dans l'interface et dans les logs de l'API.

---

## 🎬 Scénario de Démonstration (5 Étapes)

```mermaid
graph TD
    A[Étape 1: Diagnostics] --> B[Étape 2: Rangement - Put]
    B --> C[Étape 3: Récupération - Pick]
    C --> D[Étape 4: Scan QR Code]
    D --> E[Étape 5: Configuration dynamique]
```

### 1️⃣ Étape 1 : Diagnostic et Santé du Système

**Objectif** : Prouver que la base NoSQL et l'API sont pleinement connectées et fonctionnelles.

* **Action A** : Ouvrez l'URL de santé [http://127.0.0.1:8000/health](http://127.0.0.1:8000/health) dans votre navigateur.
  * *Points à souligner* : Le JSON renvoie `database: "connected"`, et confirme que le backend communique avec la base MongoDB locale.
* **Action B** : Affichez la barre latérale sur le Dashboard ([http://localhost:3000](http://localhost:3000)).
  * *Points à souligner* : Les indicateurs de statut matériel (Hardware Status) affichent en vert :
    * **MongoDB NoSQL** : Connected (FastAPI backend actif).
    * **ESP32 Controller** : Simulation Active (avec l'adresse IP par défaut).

---

### 2️⃣ Étape 2 : Mode Rangement (Put-to-Light)

**Objectif** : Démontrer l'aide au rangement d'un nouveau produit entrant selon la classification ABC.

* **Action A** : Rendez-vous sur l'onglet **Mode Rangement (Put)**.
* **Action B** : Sélectionnez un ordinateur portable dans la liste déroulante (ex: `HP Pavilion Aero...`).
* **Action C** : Observez la fiche produit et la cible de stockage :
  * *Cible de stockage (Target)* : La case **B1** s'affiche en surbrillance avec un halo bleu.
  * *Indication LED* : Une notification s'affiche en bas indiquant qu'une requête Wi-Fi a été émulée : `GET http://192.168.1.50/allumer?case=B1&color=blue&action=on`.
* **Action D** : Expliquez la logique **Pareto/ABC** :
  * Ce produit est affecté à la rangée **B** car sa fréquence de vente est modérée.
  * Il est affecté à la colonne **1** car c'est un **Laptop** (les colonnes 2 et 3 sont réservées aux téléphones et montres).
  * La LED bleue brille de manière **continue** pour indiquer un rangement.

---

### 3️⃣ Étape 3 : Mode Récupération (Pick-to-Light)

**Objectif** : Démontrer l'assistance au prélèvement rapide pour la préparation d'une commande.

* **Action A** : Basculez sur l'onglet **Mode Récupération (Pick)**.
* **Action B** : Choisissez une montre connectée (ex: `Noise ColorFit...`).
* **Action C** : Observez le changement de comportement :
  * Le grand écran affiche le repère visuel (l'image réelle du produit issue de la base MongoDB).
  * La case cible est **A3** (Rangée A car c'est un produit très vendu, colonne 3 car c'est une montre).
  * La LED de la case s'allume en **Blanc Clignotant** (Blink).
  * La notification indique l'envoi de la commande : `GET http://192.168.1.50/allumer?case=A3&color=white&action=blink`.
* **Action D** : Expliquez le comportement non-bloquant de l'ESP32 :
  * Pour économiser l'énergie et ne pas surcharger visuellement l'opérateur, la LED s'éteint automatiquement après **15 secondes** (TTL).

---

### 4️⃣ Étape 4 : Simulation de Scan QR Code Réel

**Objectif** : Démontrer comment un opérateur utilise un scanner physique ou une caméra en entrepôt.

* **Action A (Saisie manuelle)** : Dans la barre latérale sous "QR Code Scan Simulation", entrez `phone_005` (un identifiant de smartphone) et cliquez sur **Scan Product**.
  * *Résultat* : Le système sélectionne instantanément le smartphone, active la case de stockage correspondante (ex: **A2**) et déclenche la LED bleue/blanche selon l'onglet actif.
* **Action B (Scan caméra en temps réel)** :
  1. Sélectionnez un produit dans le sélecteur (ex: `laptop_001`). Son QR Code de test s'affiche à l'écran dans sa fiche descriptive (visualisez-le sous l'image du produit).
  2. Affichez ce QR code sur l'écran d'un smartphone (ou prenez une photo).
  3. Dans la barre latérale du dashboard, cliquez sur l'icône de caméra 📷 pour lancer la webcam.
  4. Présentez l'écran de votre smartphone devant la webcam de votre ordinateur.
  5. *Résultat* : La caméra scanne le QR code, se referme et sélectionne automatiquement le produit correspondant.
* **Action C (Raccourcis en un clic sans caméra)** :
  * Si vous n'avez pas de webcam ou de second écran, cliquez simplement sur l'un des boutons de raccourci en bas de la carte de scan dans la barre latérale (ex: `laptop_001`, `phone_005` ou `watch_010`).
  * *Résultat* : Le produit est instantanément sélectionné, émulant un scan de code-barres réussi.


---

### 5️⃣ Étape 5 : Configuration dynamique à chaud

**Objectif** : Prouver la flexibilité de la configuration stockée en base NoSQL sans nécessiter de redémarrage des serveurs.

* **Action A** : Cliquez sur l'onglet **Configuration**.
* **Action B** : Modifiez l'adresse IP de l'ESP32 par `192.168.1.99` et décochez "Mode Simulation".
* **Action C** : Cliquez sur **Sauvegarder la configuration**.
* **Action D** : Retournez sur l'onglet Put ou Pick et sélectionnez un produit.
  * *Résultat* : Observez dans la notification que le système essaie maintenant d'envoyer la commande réseau à la nouvelle IP `http://192.168.1.99/...`.
  * Le statut matériel de l'ESP32 dans la barre latérale passe de "Simulation Active" à "Connecté".
* **Action E (Facultatif)** : Ouvrez la collection `config` de MongoDB pour montrer le document mis à jour en temps réel :
  ```json
  {
    "_id": "system_config",
    "esp32_ip": "192.168.1.99",
    "mock_esp32": false
  }
  ```

---

## 💡 Conseils pour une Démo Réussie

* **Consultez les logs de l'API** : Si vous lancez le projet avec `start.bat`, gardez un œil sur le terminal FastAPI. Chaque commande lumineuse y affiche une trace claire indiquant l'envoi de la requête réseau.
* **Réinitialisez la base si besoin** : Si vous avez modifié des emplacements ou souhaitez repartir de zéro, vous pouvez simplement relancer `scripts/mongo_migration.py` pour réimporter le dataset propre des 297 produits.
