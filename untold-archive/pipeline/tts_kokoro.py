"""Free, offline voiceover with Kokoro (kokoro-onnx).

Usage:
    python tts_kokoro.py script.txt out.wav [--voice bm_george] [--speed 0.92]

Blank lines in the script become slightly longer pauses.

Setup (once per machine):
    python3 -m venv ~/.kokoro-venv
    ~/.kokoro-venv/bin/pip install kokoro-onnx soundfile
    mkdir -p ~/.kokoro-models && cd ~/.kokoro-models
    curl -LO https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
    curl -LO https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin

Run it with ~/.kokoro-venv/bin/python. Kokoro's model is Apache-2.0 licensed,
so the audio can be used commercially with no credit required.
"""

import argparse
from pathlib import Path

import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

MODELS = Path.home() / ".kokoro-models"


def synth(text, voice, speed, kokoro):
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    chunks, sr = [], 24000
    for p in paragraphs:
        audio, sr = kokoro.create(" ".join(p.split()), voice=voice, speed=speed, lang="en-gb" if voice.startswith("b") else "en-us")
        chunks += [audio, np.zeros(int(sr * 0.35), dtype=audio.dtype)]
    return np.concatenate(chunks), sr


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("script")
    ap.add_argument("out")
    ap.add_argument("--voice", default="bm_george")
    ap.add_argument("--speed", type=float, default=0.92)
    a = ap.parse_args()
    kokoro = Kokoro(str(MODELS / "kokoro-v1.0.onnx"), str(MODELS / "voices-v1.0.bin"))
    audio, sr = synth(Path(a.script).read_text(), a.voice, a.speed, kokoro)
    sf.write(a.out, audio, sr)
    print(f"{a.out}: {len(audio) / sr:.1f}s")


if __name__ == "__main__":
    main()
