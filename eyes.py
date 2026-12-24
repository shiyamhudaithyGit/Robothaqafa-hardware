"""Animate two SSD1306 OLED "eyes" in sync.

Both displays have the same I2C address (0x3C), so a TCA9548A multiplexer
selects which one receives each frame.
"""
import random
import time

from luma.core.interface.serial import i2c
from luma.core.render import canvas
from luma.oled.device import ssd1306
from smbus2 import SMBus

I2C_BUS = 7          # pins 3 (SDA) and 5 (SCL) on the Jetson Orin Nano
MUX_ADDRESS = 0x70
OLED_ADDRESS = 0x3C
CHANNELS = (0, 1)    # multiplexer channels for the two eyes

CENTER_X, CENTER_Y = 64, 32
EYE_RADIUS = 25
PUPIL_RADIUS = 10
LOOK_OFFSET = 10     # pixels the pupil moves when looking sideways


class Eyes:
    def __init__(self, bus):
        self.bus = bus
        self.displays = []
        for channel in CHANNELS:
            self._select(channel)
            display = ssd1306(i2c(port=I2C_BUS, address=OLED_ADDRESS))
            self.displays.append((channel, display))

    def _select(self, channel):
        self.bus.write_byte(MUX_ADDRESS, 1 << channel)

    def _draw_both(self, draw_frame):
        for channel, display in self.displays:
            self._select(channel)
            with canvas(display) as draw:
                draw_frame(draw)

    def look(self, offset=0):
        def frame(draw):
            x, y, r, p = CENTER_X, CENTER_Y, EYE_RADIUS, PUPIL_RADIUS
            draw.ellipse([x - r, y - r, x + r, y + r], outline=255, fill=255)
            draw.ellipse([x - p + offset, y - p, x + p + offset, y + p], outline=0, fill=0)
        self._draw_both(frame)

    def blink(self):
        for height in (25, 15, 5, 0, 5, 15, 25):
            def frame(draw, h=height):
                draw.ellipse(
                    [CENTER_X - EYE_RADIUS, CENTER_Y - h, CENTER_X + EYE_RADIUS, CENTER_Y + h],
                    outline=255, fill=255,
                )
            self._draw_both(frame)
            time.sleep(0.05)
        self.look()

    def look_around(self):
        for offset in (-LOOK_OFFSET, 0, LOOK_OFFSET, 0):
            self.look(offset)
            time.sleep(random.uniform(0.5, 1.0) if offset else 0.3)


def main():
    with SMBus(I2C_BUS) as bus:
        eyes = Eyes(bus)
        eyes.look()
        actions = [eyes.look, eyes.blink, eyes.look_around]
        try:
            while True:
                random.choices(actions, weights=[5, 4, 3])[0]()
                time.sleep(random.uniform(1.0, 3.5))
        except KeyboardInterrupt:
            print("Stopped.")


if __name__ == "__main__":
    main()
