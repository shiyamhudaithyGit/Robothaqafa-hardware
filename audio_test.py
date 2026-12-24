"""Record from the microphone array, amplify the clip and play it back.

Needs alsa-utils and sox. Run `arecord -l` and `aplay -l` to list your devices.
"""
import argparse
import subprocess
import tempfile
from pathlib import Path


def run(*command):
    subprocess.run([str(part) for part in command], check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mic", default="plughw:CARD=Array,DEV=0")
    parser.add_argument("--speaker", default="plughw:CARD=Audio,DEV=0")
    parser.add_argument("--seconds", type=int, default=5)
    parser.add_argument("--gain", type=float, default=3)
    args = parser.parse_args()

    with tempfile.TemporaryDirectory() as folder:
        recording = Path(folder) / "recording.wav"
        louder = Path(folder) / "louder.wav"

        print(f"Recording for {args.seconds} seconds. Say something!")
        run("arecord", "-D", args.mic, "-f", "S16_LE", "-r", 16000, "-c", 2, "-d", args.seconds, recording)
        run("sox", recording, louder, "vol", args.gain)
        print("Playing it back.")
        run("aplay", "-D", args.speaker, louder)


if __name__ == "__main__":
    main()
