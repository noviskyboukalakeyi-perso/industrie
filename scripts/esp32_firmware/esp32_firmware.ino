/**
 * SYSTEME LOGISTIQUE INTELLIGENT (INDUSTRIE 4.0) - VERSION 2.0
 * Firmware ESP32 : Commande sans fil du ruban LED via HTTP/Wi-Fi
 * 
 * Ce code permet à l'ESP32 d'héberger un mini-serveur web. Le serveur reçoit
 * des requêtes HTTP (ex: http://192.168.1.50/allumer?case=A2&color=blue&action=on)
 * pour piloter un ruban LED adressable WS2812B (Neopixel) installé sur les étagères.
 * 
 * Pour assurer des performances de niveau industriel, ce code utilise une logique
 * d'allumage et de clignotement NON-BLOQUANTE (sans delay()) afin de maintenir
 * le serveur web réactif à tout moment. Il intègre aussi une extinction automatique.
 */

#include <WiFi.h>
#include <WebServer.h>
#include <Adafruit_NeoPixel.h>

// --- CONFIGURATION WI-FI ---
const char* ssid     = "VOTRE_SSID_WIFI";
const char* password = "VOTRE_MOT_DE_PASSE_WIFI";

// --- CONFIGURATION MATERIELLE (LEDs) ---
#define LED_PIN      13   // GPIO de l'ESP32 connecté au Data In du ruban LED
#define NUM_PIXELS   9    // 9 cases dans notre matrice (A1 à C3)

// Initialisation du ruban de LEDs WS2812B
Adafruit_NeoPixel pixels(NUM_PIXELS, LED_PIN, NEO_GRB + NEO_KHZ800);

// --- CONFIGURATION DU SERVEUR WEB ---
WebServer server(80);

// --- STRUCTURE DE GESTION DES LEDS ---
enum LedAction { LED_OFF, LED_ON_SOLID, LED_BLINK };

struct CaseLedState {
  int pixelIndex;          // Index physique de la LED sur le ruban (0 à 8)
  LedAction action;        // Action actuelle : Eteint, Fixe, Clignotant
  uint32_t color;          // Couleur RGB actuelle
  bool blinkState;         // Etat de clignotement (allume/eteint)
  unsigned long lastBlink; // Dernier timestamp de clignotement
  unsigned long activeSince;// Timestamp du debut de l'allumage (pour extinction auto)
};

// Cartographie de la matrice physique (3 lignes x 3 colonnes)
// A1-C3 -> Indices 0-8 sur le ruban LED
// Ligne A : Hautes ventes | Colonne 1 : Laptops, 2 : Téléphones, 3 : Montres
CaseLedState cases[NUM_PIXELS] = {
  {0, LED_OFF, 0, false, 0, 0}, // Case A1 (Laptop - Vente Forte)
  {1, LED_OFF, 0, false, 0, 0}, // Case A2 (Phone - Vente Forte)
  {2, LED_OFF, 0, false, 0, 0}, // Case A3 (Watch - Vente Forte)
  {3, LED_OFF, 0, false, 0, 0}, // Case B1 (Laptop - Vente Moyenne)
  {4, LED_OFF, 0, false, 0, 0}, // Case B2 (Phone - Vente Moyenne)
  {5, LED_OFF, 0, false, 0, 0}, // Case B3 (Watch - Vente Moyenne)
  {6, LED_OFF, 0, false, 0, 0}, // Case C1 (Laptop - Vente Faible)
  {7, LED_OFF, 0, false, 0, 0}, // Case C2 (Phone - Vente Faible)
  {8, LED_OFF, 0, false, 0, 0}  // Case C3 (Watch - Vente Faible)
};

// Paramètres de temporisation
const unsigned long BLINK_INTERVAL = 300;   // Vitesse de clignotement (300ms)
const unsigned long AUTO_OFF_TIMEOUT = 15000; // Extinction automatique après 15s

// --- FONCTIONS AUXILIAIRES ---

// Résout l'ID de la case (ex: "B2") en un index du ruban LED (0 à 8)
int getCaseIndex(String caseId) {
  caseId.toUpperCase();
  if (caseId.length() < 2) return -1;
  
  char row = caseId.charAt(0);
  char col = caseId.charAt(1);
  
  int rowIndex = -1;
  if (row == 'A') rowIndex = 0;
  else if (row == 'B') rowIndex = 1;
  else if (row == 'C') rowIndex = 2;
  
  int colIndex = col - '1'; // '1' -> 0, '2' -> 1, '3' -> 2
  
  if (rowIndex >= 0 && rowIndex <= 2 && colIndex >= 0 && colIndex <= 2) {
    return rowIndex * 3 + colIndex;
  }
  return -1; // Case invalide
}

// Convertit un nom de couleur en valeur RGB 32-bit Neopixel
uint32_t parseColor(String colorName) {
  colorName.toLowerCase();
  if (colorName == "blue")   return pixels.Color(0, 0, 255);
  if (colorName == "white")  return pixels.Color(255, 255, 255);
  if (colorName == "green")  return pixels.Color(0, 255, 0);
  if (colorName == "yellow") return pixels.Color(255, 180, 0);
  if (colorName == "red")    return pixels.Color(255, 0, 0);
  return pixels.Color(255, 255, 255); // Couleur par defaut
}

// --- HANDLERS DU SERVEUR WEB ---

void handleRoot() {
  String msg = "{\"status\":\"online\",\"system\":\"Smart Warehouse ESP32\",\"version\":\"2.0\"}";
  server.send(200, "application/json", msg);
}

// GET /allumer?case=B2&color=blue&action=on
void handleAllumer() {
  if (!server.hasArg("case")) {
    server.send(400, "application/json", "{\"error\":\"Parametre 'case' manquant\"}");
    return;
  }
  
  String caseId = server.arg("case");
  int index = getCaseIndex(caseId);
  
  if (index == -1) {
    server.send(400, "application/json", "{\"error\":\"Case invalide. Choisissez entre A1 et C3\"}");
    return;
  }
  
  // Analyse de la couleur (defaut: blue pour Rangement/Put, white pour Recuperation/Pick)
  String colorStr = server.hasArg("color") ? server.arg("color") : "blue";
  uint32_t color = parseColor(colorStr);
  
  // Analyse de l'action (defaut: fixe 'on')
  String actionStr = server.hasArg("action") ? server.arg("action") : "on";
  LedAction action = LED_ON_SOLID;
  if (actionStr == "blink") {
    action = LED_BLINK;
  } else if (actionStr == "off") {
    action = LED_OFF;
  }
  
  // Appliquer le nouvel état
  cases[index].action = action;
  cases[index].color = color;
  cases[index].blinkState = true;
  cases[index].lastBlink = millis();
  cases[index].activeSince = millis(); // Demarrage du chrono extinction auto
  
  // Eteindre les autres LEDs pour guider l'attention de l'operateur sur la case cible
  for (int i = 0; i < NUM_PIXELS; i++) {
    if (i != index) {
      cases[i].action = LED_OFF;
    }
  }
  
  String resp = "{\"status\":\"ok\",\"case\":\"" + caseId + "\",\"index\":" + String(index) + ",\"action\":\"" + actionStr + "\",\"color\":\"" + colorStr + "\"}";
  server.send(200, "application/json", resp);
}

// GET /eteindre
void handleEteindre() {
  for (int i = 0; i < NUM_PIXELS; i++) {
    cases[i].action = LED_OFF;
  }
  server.send(200, "application/json", "{\"status\":\"ok\",\"message\":\"Toutes les LEDs sont eteintes\"}");
}

// --- INITIALISATION ---

void setup() {
  Serial.begin(115200);
  
  // Démarrer le ruban LED
  pixels.begin();
  pixels.show(); // Tout éteindre au départ
  
  Serial.println();
  Serial.print("Connexion au Wi-Fi : ");
  Serial.println(ssid);
  
  WiFi.begin(ssid, password);
  
  // Indicateur de connexion en cours (LED Bleue clignote lentement)
  int ledIndex = 0;
  while (WiFi.status() != WL_CONNECTED) {
    pixels.setPixelColor(0, pixels.Color(0, 0, 50));
    pixels.show();
    delay(250);
    pixels.setPixelColor(0, 0);
    pixels.show();
    delay(250);
    Serial.print(".");
  }
  
  // Connexion réussie : allumer tout en Vert pendant 1.5s
  Serial.println("");
  Serial.println("Wi-Fi Connecte !");
  Serial.print("Adresse IP : ");
  Serial.println(WiFi.localIP());
  
  for(int i=0; i<NUM_PIXELS; i++) {
    pixels.setPixelColor(i, pixels.Color(0, 50, 0));
  }
  pixels.show();
  delay(1500);
  for(int i=0; i<NUM_PIXELS; i++) {
    pixels.setPixelColor(i, 0);
  }
  pixels.show();
  
  // Déclaration des routes de l'API REST
  server.on("/", HTTP_GET, handleRoot);
  server.on("/allumer", HTTP_GET, handleAllumer);
  server.on("/eteindre", HTTP_GET, handleEteindre);
  
  server.begin();
  Serial.println("Serveur HTTP ESP32 demarre.");
}

// --- BOUCLE PRINCIPALE DE CONTROLE (NON-BLOQUANTE) ---

void loop() {
  server.handleClient();
  
  unsigned long now = millis();
  bool stripChanged = false;
  
  for (int i = 0; i < NUM_PIXELS; i++) {
    // 1. Gestion de l'extinction automatique (TTL de 15 secondes)
    if (cases[i].action != LED_OFF && (now - cases[i].activeSince >= AUTO_OFF_TIMEOUT)) {
      cases[i].action = LED_OFF;
      stripChanged = true;
      Serial.print("Extinction auto de la case ");
      Serial.println(i);
    }
    
    // 2. Traitement des états physiques des pixels
    if (cases[i].action == LED_OFF) {
      if (pixels.getPixelColor(cases[i].pixelIndex) != 0) {
        pixels.setPixelColor(cases[i].pixelIndex, 0);
        stripChanged = true;
      }
    } 
    else if (cases[i].action == LED_ON_SOLID) {
      if (pixels.getPixelColor(cases[i].pixelIndex) != cases[i].color) {
        pixels.setPixelColor(cases[i].pixelIndex, cases[i].color);
        stripChanged = true;
      }
    } 
    else if (cases[i].action == LED_BLINK) {
      if (now - cases[i].lastBlink >= BLINK_INTERVAL) {
        cases[i].blinkState = !cases[i].blinkState;
        cases[i].lastBlink = now;
        
        if (cases[i].blinkState) {
          pixels.setPixelColor(cases[i].pixelIndex, cases[i].color);
        } else {
          pixels.setPixelColor(cases[i].pixelIndex, 0);
        }
        stripChanged = true;
      }
    }
  }
  
  // Si un pixel a changé d'état, on rafraîchit l'affichage physique
  if (stripChanged) {
    pixels.show();
  }
  
  // Petite pause pour relâcher le CPU de l'ESP32
  delay(10);
}
