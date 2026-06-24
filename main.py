import time
import threading
import math
import json
import hardware
import config
import paho.mqtt.client as mqtt
from rpi_rf import RFDevice

connected = False
breathing_lock = threading.Lock()
breathing_active = False


# --- Connection breathing ---

def start_breathing():
    global breathing_active
    with breathing_lock:
        breathing_active = True
        t = threading.Thread(target=_run_breathing, daemon=True)
        t.start()


def stop_breathing():
    global breathing_active
    with breathing_lock:
        breathing_active = False


def _run_breathing():
    start = time.time()
    while True:
        with breathing_lock:
            if not breathing_active:
                break
        elapsed = time.time() - start
        brightness = (math.sin(elapsed * math.pi * 2 / 4) + 1) / 2
        brightness = int(brightness ** 2 * 30)
        # Sweep arms in sequence for a slow spin effect
        arm = int(elapsed * 1.5) % 6
        hardware.off()
        hardware.set_arm(arm, brightness)
        time.sleep(0.05)
    hardware.off()


# --- 433MHz receive loop ---

def start_rf_receive(publish_fn):
    t = threading.Thread(target=_rf_receive_loop, args=(publish_fn,), daemon=True)
    t.start()


def _rf_receive_loop(publish_fn):
    rx = RFDevice(config.GPIO_RX)
    rx.enable_rx()
    last_ts = None
    while True:
        if rx.rx_code_timestamp != last_ts:
            last_ts = rx.rx_code_timestamp
            payload = json.dumps({
                "code":         rx.rx_code,
                "protocol":     rx.rx_proto,
                "pulse_length": rx.rx_pulselength,
            })
            publish_fn(config.TOPIC_RF_RECEIVED, payload)
            print(f"RF rx: {payload}")
        time.sleep(0.01)


# --- MQTT ---

def on_connect(client, userdata, flags, rc):
    global connected
    print(f"Connected to broker (rc={rc})")
    connected = True
    stop_breathing()
    for topic in (config.TOPIC_RF_TRANSMIT,
                  config.TOPIC_GLOW_ARM,
                  config.TOPIC_GLOW_ALL,
                  config.TOPIC_GLOW_OFF):
        client.subscribe(topic)


def on_disconnect(client, userdata, rc):
    global connected
    print(f"Disconnected from broker (rc={rc})")
    connected = False
    start_breathing()


def on_message(client, userdata, msg):
    topic   = msg.topic
    payload = msg.payload.decode().strip()

    if topic == config.TOPIC_RF_TRANSMIT:
        try:
            data = json.loads(payload)
            tx = RFDevice(config.GPIO_TX)
            tx.enable_tx()
            tx.tx_code(
                data["code"],
                data.get("protocol", 1),
                data.get("pulse_length", 350),
                data.get("repeat", 10),
            )
            tx.cleanup()
            print(f"RF tx: {payload}")
        except Exception as e:
            print(f"RF transmit error: {e}")

    elif topic == config.TOPIC_GLOW_ARM:
        try:
            data = json.loads(payload)
            hardware.set_arm(int(data["arm"]), int(data["brightness"]))
        except Exception as e:
            print(f"Glow arm error: {e}")

    elif topic == config.TOPIC_GLOW_ALL:
        try:
            data = json.loads(payload)
            hardware.set_all(int(data["brightness"]))
        except Exception as e:
            print(f"Glow all error: {e}")

    elif topic == config.TOPIC_GLOW_OFF:
        hardware.off()


hardware.setup()
start_breathing()

client = mqtt.Client()
client.on_connect    = on_connect
client.on_disconnect = on_disconnect
client.on_message    = on_message

client.reconnect_delay_set(min_delay=1, max_delay=20)
client.connect_async(config.BROKER, config.PORT)
client.loop_start()

start_rf_receive(client.publish)

while True:
    time.sleep(1)
