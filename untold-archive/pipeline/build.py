"""Turn a story.json into a finished Short: Kokoro voice, captions, images, mp4.

    ~/.kokoro-venv/bin/python build.py ../videos/002-roanoke/story.json

story.json:
{
  "label": "Untold Archive · File 002",
  "output": "roanoke.mp4",
  "voice": "bm_george", "speed": 0.92,          (optional)
  "paragraphs": [
    {"text": "One or two sentences.", "image": "assets/img01.jpg",
     "mode": "fit" | "cover", "zoom": "in" | "out", "focus": [x, y]},
    ...
  ],
  "post": {"youtube_title": "...", "caption": "...", "description": "...", "tags": [...]}
}

Each paragraph is one shot. The voice is made one sentence at a time, so the
caption timing comes from the real audio, not a guess at the whole script.
"""

import json
import re
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

sys.path.insert(0, str(Path(__file__).parent))
import make_short  # noqa: E402

MODELS = Path.home() / ".kokoro-models"
SENTENCE_GAP = 0.22
PARAGRAPH_GAP = 0.45
TAIL = 1.0


def _voiced_bounds(audio, sr):
    """Start and end (seconds) of the audible part of a clip."""
    env = np.abs(audio)
    thresh = max(env.max() * 0.04, 1e-4)
    idx = np.where(env > thresh)[0]
    if not len(idx):
        return 0.0, len(audio) / sr
    return idx[0] / sr, idx[-1] / sr


def _syllables(word):
    """Rough spoken length of a word, in syllables (numbers count as spoken)."""
    w = word.lower()
    n = 0.0
    for num in re.findall(r"\d+", w):
        n += 2.0 * len(num) - (1 if len(num) == 4 else 0)  # 1590 -> fifteen ninety
    letters = re.sub(r"[^a-z]", "", w)
    if letters:
        n += max(1, len(re.findall(r"[aeiouy]+", letters)) - (1 if letters.endswith("e") and len(letters) > 3 else 0))
    if re.search(r"[,;:]$|\.\.\.$", word):
        n += 0.8  # short pause after a comma or ellipsis
    return n + 0.3


def _word_times(sentence, t0, t1):
    """Spread a sentence's words over its audible span, weighted by length."""
    words = sentence.split()
    weights = [_syllables(w) for w in words]
    total = sum(weights)
    out, t = [], t0
    for w, wt in zip(words, weights):
        d = (t1 - t0) * wt / total
        out.append({"text": w, "type": "word", "start": round(t, 3), "end": round(t + d * 0.92, 3)})
        t += d
    return out


def main(story_path):
    story_path = Path(story_path).resolve()
    folder = story_path.parent
    story = json.loads(story_path.read_text())
    voice = story.get("voice", "bm_george")
    speed = story.get("speed", 1.0)
    lang = "en-gb" if voice.startswith("b") else "en-us"
    kokoro = Kokoro(str(MODELS / "kokoro-v1.0.onnx"), str(MODELS / "voices-v1.0.bin"))

    sr = 24000
    pieces, words, segments = [], [], []
    t = 0.25
    pieces.append(np.zeros(int(sr * t), dtype=np.float32))
    for pi, para in enumerate(story["paragraphs"]):
        seg_start = 0.0 if pi == 0 else t - PARAGRAPH_GAP / 2
        sentences = [s for s in re.split(r"(?<=[.!?])\s+", para["text"].strip()) if s]
        for si, sentence in enumerate(sentences):
            spoken = sentence.replace("—", ", ")
            audio, sr = kokoro.create(spoken, voice=voice, speed=speed, lang=lang)
            audio = audio.astype(np.float32)
            a0, a1 = _voiced_bounds(audio, sr)
            words += _word_times(sentence, t + a0, t + a1)
            pieces.append(audio)
            t += len(audio) / sr
            gap = SENTENCE_GAP if si < len(sentences) - 1 else PARAGRAPH_GAP
            pieces.append(np.zeros(int(sr * gap), dtype=np.float32))
            t += gap
        seg = {k: para[k] for k in ("image", "mode", "zoom", "focus") if k in para}
        seg["start"] = round(seg_start, 3)
        segments.append(seg)

    end = t - PARAGRAPH_GAP + TAIL
    for i, seg in enumerate(segments):
        seg["end"] = segments[i + 1]["start"] if i + 1 < len(segments) else round(end, 3)

    audio = np.concatenate(pieces)
    sf.write(folder / "voice.wav", audio, sr)
    (folder / "words.json").write_text(json.dumps({"words": words}, indent=1))
    spec = {
        "audio": "voice.wav",
        "words": "words.json",
        "label": story["label"],
        "output": story["output"],
        "ambience": True,
        "segments": segments,
    }
    (folder / "spec.json").write_text(json.dumps(spec, indent=1))
    print(f"voice {len(audio) / sr:.1f}s, {len(segments)} shots")
    make_short.main(folder / "spec.json")


if __name__ == "__main__":
    main(sys.argv[1])
