# The Raspberry Pi kit

The kit used for the camera and sensor work. Nothing has been run on the Pi yet, so every performance statement is
"pending" until a script produces a number on a named device. Specs quoted from memory are tagged "(to verify)". What to
build with it: [ideas.md](ideas.md#vision-sensors-and-the-pi).

## The kit

![FrugalAI kit, original photo](images/frugalai-kit-original.jpg)

*Image file: images/frugalai-kit-original.jpg*

![FrugalAI kit with every item boxed, named and described](images/frugalai-kit-annotated.jpg)

*Image file: images/frugalai-kit-annotated.jpg*

The Arduino side, close-up (items 3, 5 and 7 in the legend are best guesses, to verify):

![Arduino-side kit parts: servo, Uno-type board, sensor modules and sensor shield](images/frugalai-arduino-kit-annotated.jpg)

*Image file: images/frugalai-arduino-kit-annotated.jpg*

## The Pi 3

A Raspberry Pi 3 inside a black two-part case. The chip marking reads "BROADCOM BCM2837..." with no metal cap, which is
consistent with a Pi 3 Model B (confirm from the text on the board). The 40-pin GPIO header, the CSI camera and DSI
display sockets, full-size HDMI, USB and Ethernet are reachable through the case (that a camera ribbon fits through the
gap is to verify).

![Raspberry Pi 3 in its black case, base removed, board visible through the cut-outs](images/frugalai-rpi3_with_cover.jpg)

*Image file: images/frugalai-rpi3_with_cover.jpg*

## Inventory

| Item | What it does for us | Confidence |
|---|---|---|
| Raspberry Pi 3 Model B | The edge computer: quad-core ARM CPU, 1 GB RAM, WiFi, Bluetooth, 40 GPIO pins, CSI port (to verify) | SoC marking read from the photo; revision still to read |
| CanaKit 2.5A power supply | Powers the Pi; under-powering causes throttling | Read from box |
| Arduino Uno-type board and Sensor Shield V4.0 | Sensors and servos; no vision | Printed text and kit sheet |
| DHT11 sensor | Temperature and humidity | Visually clear |
| SG90 micro servo and extension cables | Pan, latch or pointer | Text readable in the close-up |
| STM32 "Blue Pill" on a mini breadboard | Small microcontroller, about 64 KB flash and 20 KB RAM (to verify) | Visually clear |
| ST-LINK V2 programmer | Flashes the Blue Pill | Text readable |
| USB webcam | The vision input; confirm by plugging it in | Medium |
| Cat5e, HDMI and micro-USB cables, quick-start guide, blue storage box | Setup and storage | Visually clear |

One anti-static bag with a blue cable and pin headers is not yet identified.

The original kit sheet also lists an ambient light sensor and a thermistor (not yet located or confirmed).

Change the Pi's factory password before it joins any network.

## What each device can do

| Device | Role | Camera ML? |
|---|---|---|
| Old Dell laptop, CPU only | Train, export and quantise models (`code/common/devices/old-dell.md`) | Train only |
| Pi 3 Model B | Runs the deployed model with a camera; 1 GB RAM forces small models and low resolution | Yes, small models |
| Blue Pill, Arduino | Sensors, servos, relays; TinyML on sensor data | No |

The Pi 3 is a good teaching device because it is a hard target: if a recipe works there, it works on anything newer.

## Still to get or check

- A microSD card and reader; check whether a card is already in the slot, and what it holds, before the first boot.
- A working USB webcam (see the [gesture-switch notes](../code/gesture-switch/README.md) on what was tried).
- Heatsinks, a camera mount and jumper wires; optionally a USB microphone, speaker, LEDs, buzzer and a USB power meter.
- The board revision. Do not force the case shell open: release the clips one at a time, away from the ports, with the
  Pi unplugged.

## Starting the Pi, in order

1. Flash a 64-bit Raspberry Pi OS Lite with the official imager, enable SSH, set WiFi.
2. Boot, connect over ethernet or WiFi, change the password, update packages.
3. Connect the camera and confirm it works with the bundled camera tools (tool name depends on the OS version, to
   verify).
4. Create the project environment as the recipe documents (conda on a Pi 3 is not practical, to verify).
5. Run the laptop-proven script on the Pi, then log the first benchmark row.

## Starting a camera project

Each project is a folder under `code/`, copied from `code/_template/`. Record the same things so results compare:

1. **Question.** One sentence: what does the unit decide, for whom.
2. **Device.** Name, power source, camera, resolution and thread count.
3. **Model.** A pre-trained model first: name, source, licence, file size.
4. **Laptop first.** Prove the logic with a webcam before touching the Pi.
5. **Deploy.** Copy the model, run headless and offline.
6. **Measure** with the shared runner in `code/common/frugalai_common/`: frames per second, latency, temperature,
   memory, and power if a meter is added.
7. **Wrap.** A start script that runs at boot, and a README with the wiring.
8. **Own data, second pass.** Collect examples, train on the laptop, export, quantise, redeploy and compare.

The gesture switch is the first camera project: a pre-trained model exists, so the first success needs no training. Camera
data is personal: store counts or labels, never frames.

Candidate tools, none chosen until measured: MediaPipe hand models, a nano-sized detector in TFLite, ONNX Runtime or
NCNN, OpenCV, and a small classifier trained on a laptop ([finetuning-on-cpu.md](finetuning-on-cpu.md)).
