"""
Convention de topics MQTT pour le projet "industrie du futur 4.0".

Objectif: relier le logiciel (UI + API) et le système physique (Arduino/ESP32,
capteurs, LEDs) via une nomenclature unique et prévisible.

Format général:
  industrie/warehouse/<ressource>/<id>/<canal>

Exemples:
  - industrie/warehouse/cases/A1/cmd
  - industrie/warehouse/cases/A1/state
  - industrie/warehouse/scanner/event
  - industrie/warehouse/system/heartbeat
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Literal


CASE_ID = Literal[
    "A1",
    "A2",
    "A3",
    "B1",
    "B2",
    "B3",
    "C1",
    "C2",
    "C3",
]


ALL_CASE_IDS: tuple[CASE_ID, ...] = ("A1", "A2", "A3", "B1", "B2", "B3", "C1", "C2", "C3")


def is_case_id(value: str) -> bool:
    v = (value or "").strip().upper()
    return v in ALL_CASE_IDS


def normalize_case_id(value: str) -> CASE_ID:
    v = (value or "").strip().upper()
    if v not in ALL_CASE_IDS:
        raise ValueError(f"case_id invalide: {value!r}. Attendu: {', '.join(ALL_CASE_IDS)}")
    return v  # type: ignore[return-value]


@dataclass(frozen=True)
class MqttTopics:
    """
    Centralise les topics MQTT utilisés par l'entrepôt.

    - base: racine des topics (à garder stable)
    - site_id: optionnel si tu as plusieurs dispositifs/sites (ex: "site1")
    """

    base: str = "industrie/warehouse"
    site_id: str | None = None

    def _root(self) -> str:
        # Option multi-sites: industrie/warehouse/<site_id>/...
        if self.site_id:
            return f"{self.base}/{self.site_id}"
        return self.base

    # --- Système
    def system_heartbeat(self) -> str:
        return f"{self._root()}/system/heartbeat"

    def system_log(self) -> str:
        return f"{self._root()}/system/log"

    # --- Scanner / saisie produit (UI ou lecteur QR)
    def scanner_event(self) -> str:
        return f"{self._root()}/scanner/event"

    # --- Cases (A1..C3)
    def case_cmd(self, case_id: str) -> str:
        cid = normalize_case_id(case_id)
        return f"{self._root()}/cases/{cid}/cmd"

    def case_state(self, case_id: str) -> str:
        cid = normalize_case_id(case_id)
        return f"{self._root()}/cases/{cid}/state"

    def case_telemetry(self, case_id: str) -> str:
        cid = normalize_case_id(case_id)
        return f"{self._root()}/cases/{cid}/telemetry"

    def cases_state_wildcard(self) -> str:
        # Subscribe: état de toutes les cases
        return f"{self._root()}/cases/+/state"

    def cases_cmd_wildcard(self) -> str:
        # Subscribe: commandes envoyées à toutes les cases (utile debug)
        return f"{self._root()}/cases/+/cmd"


def iter_case_topics(topics: MqttTopics, case_ids: Iterable[str] = ALL_CASE_IDS) -> dict[str, dict[str, str]]:
    """
    Utile pour initialiser un dashboard ou déclarer "la matrice" des topics.
    Retour:
      { "A1": {"cmd": "...", "state": "...", "telemetry": "..."}, ... }
    """
    out: dict[str, dict[str, str]] = {}
    for cid in case_ids:
        cid_norm = normalize_case_id(str(cid))
        out[cid_norm] = {
            "cmd": topics.case_cmd(cid_norm),
            "state": topics.case_state(cid_norm),
            "telemetry": topics.case_telemetry(cid_norm),
        }
    return out


# --- Payloads (recommandations)
#
# 1) Commande LED (publié par logiciel -> physique) sur: .../cases/<id>/cmd
#
#    {
#      "type": "led",
#      "action": "on" | "off" | "blink",
#      "color": "red" | "green" | "blue" | "white" | "yellow",
#      "period_ms": 300,          # optionnel (blink)
#      "ttl_ms": 15000,           # optionnel: auto-extinction côté firmware
#      "correlation_id": "uuid",  # optionnel: pour tracer une demande
#      "ts": 1710000000           # epoch seconds (optionnel)
#    }
#
# 2) Etat case (publié par physique -> logiciel) sur: .../cases/<id>/state
#
#    {
#      "is_occupied": true,
#      "last_seen_product_id": "phone_042",  # si tu as un lecteur local
#      "led": {"on": true, "color": "green", "mode": "solid"},
#      "ts": 1710000001
#    }
#
# 3) Evènement scanner (publié par UI/lecteur -> logiciel/physique) sur: .../scanner/event
#
#    {
#      "product_id": "laptop_001",
#      "mode": "put_to_light" | "pick_to_light",
#      "ts": 1710000002
#    }

