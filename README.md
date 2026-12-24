# RoboThaqafa: Hardware and Eye Animation

My hardware work on RoboThaqafa, an Arabic-speaking tabletop robot that teaches children about Saudi history and culture. I worked on it as a Robotics Engineering Intern at AIDA Lab, Riyadh.

RoboThaqafa is a team project. This repo covers only my hardware integration, not the robot's speech or AI software.

## What's here

- **`eyes.py`**: animates two OLED eyes in sync, with random blinking and looking left and right.
- **`audio_test.py`**: records speech, amplifies it and plays it back to check the microphone and speaker.

## Hardware

| Part | Details |
|---|---|
| Computer | NVIDIA Jetson Orin Nano, JetPack 6.2.1 |
| Eyes | 2 × SSD1306 OLED, 0.96", 128×64 |
| Multiplexer | TCA9548A |
| Microphone | ReSpeaker XVF3800 USB 4-mic array |
| Speaker | Mini stereo speakers through a USB audio adapter |

## Two eyes, one address

Both displays use the I2C address `0x3C`, so they can't share a bus directly. The multiplexer connects one at a time, and the code sends each frame to both, so the eyes move together.

| From | To |
|---|---|
| Jetson pin 1 (3.3 V) | Multiplexer VIN, both OLED VCC |
| Jetson pin 6 (GND) | Multiplexer GND, both OLED GND |
| Jetson pin 3 (SDA) | Multiplexer SDA |
| Jetson pin 5 (SCL) | Multiplexer SCL |
| Multiplexer SD0 / SC0 | OLED 1 SDA / SCL |
| Multiplexer SD1 / SC1 | OLED 2 SDA / SCL |

## Running it

```bash
sudo apt install alsa-utils sox
pip install -r requirements.txt
sudo i2cdetect -y -r 7   # the multiplexer should appear at 0x70
sudo python3 eyes.py
python3 audio_test.py
```

If `sudo python3` can't find the libraries, install them with `sudo pip install -r requirements.txt`.

## Problems solved

| Problem | Fix |
|---|---|
| Both displays had the same address | Added an I2C multiplexer |
| Microphone was not detected | Replaced a charge-only USB cable with a data cable |
| Jetson has no audio jack | Used a USB audio adapter |
| Speaker was too quiet | Amplified the audio three times with SoX |

## Next step

A head servo that turns with the eyes is planned, using a PCA9685 driver board.
