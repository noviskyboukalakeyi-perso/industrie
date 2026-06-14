from __future__ import annotations

import json
import os
import time
import uuid
from dataclasses import dataclass
from typing import Any

import paho.mqtt.client as mqtt
import requests

try:
    from topics import MqttTopics, normalize_case_id
except ImportError:
    from scripts.topics import MqttTopics, normalize_case_id


@dataclass(frozen=True)
class BridgeConfig:
    mqtt_host: str = os.getenv("MQTT_HOST", "127.0.0.1")
    mqtt_port: int = int(os.getenv("MQTT_PORT", "1883"))
    mqtt_keepalive: int = int(os.getenv("MQTT_KEEPALIVE", "60"))
    mqtt_client_id: str = os.getenv("MQTT_CLIENT_ID", f"warehouse-bridge-{uuid.uuid4().hex[:8]}")
    api_base: str = os.getenv("API_BASE", "http://127.0.0.1:8000")
    mqtt_user: str | None = os.getenv("MQTT_USER", "admin")
    mqtt_password: str | None = os.getenv("MQTT_PASSWORD", "admin")


CONFIG = BridgeConfig()
TOPICS = MqttTopics()


def _safe_json_loads(payload: bytes) -> dict[str, Any] | None:
    try:
        decoded = payload.decode("utf-8-sig", errors="replace").strip()
        if not decoded:
            return None
        data = json.loads(decoded)
        if not isinstance(data, dict):
            return None
        return data
    except (UnicodeDecodeError, json.JSONDecodeError):
        return None


def _resolve_case_id(product_id: str) -> str:
    url = f"{CONFIG.api_base.rstrip('/')}/products/{product_id}"
    response = requests.get(url, timeout=8)
    response.raise_for_status()
    data = response.json()
    case_id = str(data.get("case_id") or "").strip().upper()
    if not case_id:
        raise ValueError(f"Produit sans case_id: {product_id}")
    normalize_case_id(case_id)
    return case_id


def _build_led_cmd(mode: str) -> dict[str, Any]:
    normalized_mode = (mode or "").strip().lower()
    action = "blink" if normalized_mode == "pick_to_light" else "on"
    color = "yellow" if normalized_mode == "pick_to_light" else "green"
    return {
        "type": "led",
        "action": action,
        "color": color,
        "period_ms": 300 if action == "blink" else None,
        "ttl_ms": 15000,
        "correlation_id": str(uuid.uuid4()),
        "ts": int(time.time()),
    }


def _publish_json(client: mqtt.Client, topic: str, payload: dict[str, Any]) -> None:
    serialized = json.dumps(payload, ensure_ascii=True, separators=(",", ":"))
    info = client.publish(topic, serialized, qos=1, retain=False)
    if info.rc != mqtt.MQTT_ERR_SUCCESS:
        raise RuntimeError(f"Echec publish sur {topic} (rc={info.rc})")


def on_connect(client: mqtt.Client, _userdata: Any, _flags: dict[str, Any], rc: int, _properties: Any = None) -> None:
    if rc != 0:
        print(f"[MQTT] Connexion echouee (rc={rc})")
        return
    scanner_topic = TOPICS.scanner_event()
    client.subscribe(scanner_topic, qos=1)
    client.subscribe(TOPICS.cases_state_wildcard(), qos=0)
    print(f"[MQTT] Connecte a {CONFIG.mqtt_host}:{CONFIG.mqtt_port}")
    print(f"[MQTT] Abonne a: {scanner_topic}")
    print(f"[MQTT] Abonne a: {TOPICS.cases_state_wildcard()}")


def on_message(client: mqtt.Client, _userdata: Any, message: mqtt.MQTTMessage) -> None:
    topic = message.topic
    payload = _safe_json_loads(message.payload)
    if payload is None:
        raw = message.payload.decode("utf-8", errors="replace")
        preview = raw if len(raw) <= 120 else raw[:120] + "..."
        print(f"[WARN] Payload JSON invalide sur {topic} | brut={preview!r}")
        return

    if topic == TOPICS.scanner_event():
        product_id = str(payload.get("product_id") or "").strip()
        mode = str(payload.get("mode") or "put_to_light").strip()
        if not product_id:
            print("[WARN] scanner/event sans product_id")
            return

        try:
            case_id = _resolve_case_id(product_id)
            led_cmd = _build_led_cmd(mode)
            target_topic = TOPICS.case_cmd(case_id)
            _publish_json(client, target_topic, led_cmd)
            print(
                f"[ROUTE] product_id={product_id} mode={mode} -> case={case_id} topic={target_topic}"
            )
        except Exception as exc:  # noqa: BLE001
            print(f"[ERREUR] Routage scanner/event: {exc}")
            return

    elif topic.endswith("/state"):
        print(f"[STATE] {topic} {json.dumps(payload, ensure_ascii=True)}")


def main() -> None:
    client = mqtt.Client(
        mqtt.CallbackAPIVersion.VERSION2,
        client_id=CONFIG.mqtt_client_id,
        clean_session=True,
    )
    if CONFIG.mqtt_user:
        client.username_pw_set(CONFIG.mqtt_user, CONFIG.mqtt_password)

    client.on_connect = on_connect
    client.on_message = on_message

    client.connect(CONFIG.mqtt_host, CONFIG.mqtt_port, CONFIG.mqtt_keepalive)
    print("[BRIDGE] Pret. CTRL+C pour arreter.")
    client.loop_forever(retry_first_connection=True)


if __name__ == "__main__":
    main()
