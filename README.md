# edge-net-rf

A node in [Edge-NET](https://github.com/jackwaddington/edge-net). A Pi 3 with a PiGlow HAT and a 433MHz radio module — receives and transmits RF signals and participates in the MQTT network.

## Hardware

- Raspberry Pi 3
- [Pimoroni PiGlow](https://shop.pimoroni.com/products/piglow) — 18 RGB LEDs arranged in a spiral, I2C, sits on the 26-pin subset of the 40-pin header and physically overhangs the board edge
- 433MHz RX + TX modules — wires exit the Pi case; antenna exposed outside

## What it does

**Receives** — 433MHz RF signals decoded and published to MQTT:

| Topic | Payload | Description |
| ----- | ------- | ----------- |
| `edge-net/rf/received` | `{"code": 12345, "protocol": 1, "pulse_length": 350}` | Decoded RF signal |

**Transmits** — subscribes to transmit commands:

| Topic | Payload | Description |
| ----- | ------- | ----------- |
| `edge-net/rf/transmit` | `{"code": 12345, "protocol": 1, "pulse_length": 350, "repeat": 10}` | Transmit RF code |

**PiGlow** — network can drive the LEDs as ambient indicators:

| Topic | Payload | Description |
| ----- | ------- | ----------- |
| `edge-net/rf-node/glow/arm` | `{"arm": 0, "brightness": 128}` | Set one arm (0–5) brightness |
| `edge-net/rf-node/glow/all` | `{"brightness": 64}` | Set all arms |
| `edge-net/rf-node/glow/off` | _(any)_ | All LEDs off |

## Auto-start

```bash
sudo cp systemd/rf-node.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now rf-node
```

Or deploy via Ansible:

```bash
cd ansible
ansible-playbook -i inventory.ini playbook.yml
```
