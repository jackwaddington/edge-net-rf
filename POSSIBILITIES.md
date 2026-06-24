# What's logically possible

## 433MHz receive

Any 433MHz device in range publishes to the network — remote controls, door sensors, weather stations, power sockets. The node decodes the signal and forwards it; other nodes decide what it means.

| What it could mean | How to use it |
| ------------------ | ------------- |
| Door/window sensor open | Publish to `edge-net/home/door/front` |
| RF remote button press | Trigger scenes across Edge-NET |
| Weather station reading | Feed temperature/humidity into the data stream |
| Power socket state | Know when a device switches on or off |

## 433MHz transmit

Any node on the network can ask this node to send an RF code — controlling mains sockets, gates, older RF devices without needing their remotes.

## PiGlow as ambient indicator

18 LEDs across 6 arms. Each arm can carry independent meaning, or all arms can act together as a single ambient signal.

| Pattern | What it could mean |
| ------- | ------------------ |
| One arm lit | One system has something to report |
| Arms lighting in sequence | Activity, progress, a sweep |
| All arms dim | Quiet, idle, all OK |
| All arms bright | Alert, something needs attention |
| Colour per arm (via brightness only — no RGB) | Arm 0 = network health, arm 1 = RF activity... |
| Slow sweep when disconnected | Standard Edge-NET disconnection indicator |

## RF learning

Capture a code from an existing remote, store it, replay it. This node could act as a universal RF remote for everything in range — controlled by any node on Edge-NET.

## Presence detection

Some 433MHz PIR sensors and tags broadcast periodically. Receiving them means something (or someone) is nearby. Silence means absence.

## Bridging old RF devices into Edge-NET

The broader value: any device that speaks 433MHz but predates WiFi or MQTT can join the network through this node. It's the RF-to-MQTT bridge.

## Future track: broad-spectrum sniffing (RTL-SDR)

The cheap FS1000A-pair receiver only surfaces the handful of OOK protocols `rpi-rf` can decode, and it's noisy — poor for passively harvesting unknown devices (e.g. the temperature/humidity sensors talking to their own base stations).

The right tool for "what's out there, and what does it mean" is an **RTL-SDR USB dongle + `rtl_433`**. It demodulates properly and already recognises hundreds of off-the-shelf sensors out of the box, emitting clean JSON like `{"model": "Acurite", "id": 1234, "temperature_C": 20.1, "humidity": 55}`. Piping that into MQTT would turn this node into a live decoded-sensor feed with almost no reverse-engineering.

This is a separate hardware path (a USB SDR dongle, not the GPIO modules) and a separate software path (`rtl_433` rather than `rpi-rf`). It can run alongside the existing modules. Genuinely proprietary protocols `rtl_433` doesn't know would still need manual capture-and-correlate — capture a burst while the device's own display shows a known value, see which bits change — but that's a rainy-day project, not the foundation.
