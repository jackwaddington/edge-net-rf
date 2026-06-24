# Hardware

## Physical assembly

### PiGlow

The PiGlow was designed for the original Pi 1 (26-pin header). On the Pi 3's 40-pin header it connects to the first 26 pins only — the board physically overhangs the Pi, extending past the edge of the PCB toward the USB/Ethernet ports. This is expected and normal; no modification needed.

PiGlow uses I2C — just SDA and SCL — so it leaves all GPIO pins free for other use.

| Signal | BCM GPIO | Physical pin |
| ------ | -------- | ------------ |
| SDA    | GPIO 2   | Pin 3        |
| SCL    | GPIO 3   | Pin 5        |
| 3.3V   | —        | Pin 1        |
| GND    | —        | Pin 6        |

I2C address: `0x54` (SN3218 driver chip).

The 18 LEDs are arranged in a spiral of 6 arms, each arm with 3 LEDs. From the centre outward: white, blue, green, yellow, orange, red.

#### Mounting options

There are two ways to fit the PiGlow, and both are valid — pick based on the enclosure.

**Option A — mounted as intended (directly on the header).**
The PiGlow's 26-way socket pushes straight onto pins 1–26. LEDs face up, the board overhangs toward the USB/Ethernet edge. Simplest, most rigid, no extra parts. Constraint: orientation is fixed — you cannot rotate it 180° on the header (its power + I2C pins are all clustered at the pin-1 end, so rotating lands 3.3V on GPIO 7 and scrambles SDA/SCL — it won't power up and could stress a GPIO). If you go this way, the LEDs are only visible from above, so the case needs a clear lid or a cutout over the overhang.

**Option B — wired off-header for free orientation.**
Electrically the PiGlow only needs **4 connections**, so it doesn't need a ribbon cable — 4 individual jumper wires are enough:

| Wire | Pi physical pin |
| ---- | --------------- |
| 3.3V | Pin 1 |
| GND | Pin 6 |
| SDA | Pin 3 |
| SCL | Pin 5 |

Use **male-to-female** DuPont jumpers: the male end pushes into the 4 relevant holes of the PiGlow's underside socket (its pin 1 is the marked corner), the female end pushes onto the Pi's header pins. No soldering. This frees the PiGlow to face any direction or sit against a case panel. Notes: use stranded (not solid-core) wire if the board will move, and don't use hair-thin wire — at full brightness all 18 LEDs pull a couple hundred mA through the single 3.3V line.

Either way, the PiGlow leaves GPIO 17 and GPIO 27 free, so the 433MHz RX/TX modules below fit regardless of which option is chosen.

### 433MHz modules

RX and TX modules mounted inside or alongside the Pi case. Antenna wires exit through the case — keep them clear of metal and as vertical as possible for range.

| Signal    | BCM GPIO | Physical pin | Notes                          |
| --------- | -------- | ------------ | ------------------------------ |
| RX DATA   | GPIO 27  | Pin 13       | From receiver module DATA pin  |
| TX DATA   | GPIO 17  | Pin 11       | To transmitter module DATA pin |
| VCC (both)| —        | Pin 4 (5V)   | Modules run on 5V              |
| GND (both)| —        | Pin 9        |                                |

> ⚠️ The generic green receiver module (powered at 5V) outputs **5V logic** on its DATA pin. The Pi's GPIO is 3.3V-only, so do **not** connect it directly — use a voltage divider on RX DATA (e.g. 1kΩ + 2kΩ, giving ~3.3V) to protect GPIO 27.
>
> The receiver has 4 pins (`VCC · DATA · DATA · GND`); the two middle pins are the same data line — wire either one, leave the other open.
>
> The transmitter side is fine: the Pi's 3.3V DATA comfortably drives the FS1000A even though its VCC is 5V (slightly reduced range).

## Full GPIO map

```
Pi 3 40-pin header
│
├── Pin 1  (3.3V) ──── PiGlow VCC
├── Pin 3  (SDA)  ──── PiGlow SDA       (I2C)
├── Pin 5  (SCL)  ──── PiGlow SCL       (I2C)
├── Pin 6  (GND)  ──── PiGlow GND
│
├── Pin 4  (5V)   ──── 433MHz TX VCC
│                 ──── 433MHz RX VCC
├── Pin 9  (GND)  ──── 433MHz TX GND
│                 ──── 433MHz RX GND
│
├── Pin 11 (GPIO 17) ── 433MHz TX DATA
└── Pin 13 (GPIO 27) ── 433MHz RX DATA
```

## Dependencies

| Package   | Source                         | Notes                                    |
| --------- | ------------------------------ | ---------------------------------------- |
| `piglow`  | `pip install piglow`           | PiGlow LED driver                        |
| `rpi-rf`  | `pip install rpi-rf`           | 433MHz send/receive                      |
| `paho-mqtt`| `pip install paho-mqtt`       | MQTT                                     |
| `smbus2`  | `apt install python3-smbus2`   | I2C (required by piglow)                 |

I2C must be enabled: `raspi-config` → Interface Options → I2C → Enable.
