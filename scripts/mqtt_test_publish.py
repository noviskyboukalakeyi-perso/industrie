"""Publie un événement scanner MQTT (évite les problèmes de guillemets PowerShell)."""

from __future__ import annotations

import json
import sys
import time

import paho.mqtt.client as mqtt

try:
    from topics import MqttTopics
except ImportError:
    from scripts.topics import MqttTopics


def main() -> None:
    product_id = sys.argv[1] if len(sys.argv) > 1 else "laptop_001"
    mode = sys.argv[2] if len(sys.argv) > 2 else "put_to_light"

    topics = MqttTopics()
    payload = {
        "product_id": product_id,
        "mode": mode,
        "ts": int(time.time()),
    }

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.connect("127.0.0.1", 1883, 60)
    client.loop_start()

    topic = topics.scanner_event()
    body = json.dumps(payload, ensure_ascii=True)
    info = client.publish(topic, body, qos=1)
    info.wait_for_publish(timeout=5)

    print(f"Publie sur {topic}")
    print(body)
    client.loop_stop()
    client.disconnect()


if __name__ == "__main__":
    main()
