"""Build a vertical Untold Archive Short from a voiceover, word timings and images.

Usage:
    python3 make_short.py spec.json

The spec (JSON) lists:
    audio        path to the voiceover (mp3/wav)
    words        path to ElevenLabs Scribe words.json ({"words": [{text,start,end,type}]})
    label        small text shown at the top for the whole video
    output       path of the finished mp4
    segments     [{image, start, end, mode, zoom, focus}], times in seconds
                   image: one image path, or a list of paths shown side by side
                   mode:  "cover" fills the frame; "fit" shows the whole image over
                          a blurred, darkened copy of itself
                   zoom:  "in" or "out" (slow Ken Burns move), default "in"
                   focus: [x, y] 0-1, where a cover crop centres, default [0.5, 0.5]
    ambience     optional, true adds a quiet low ocean drone under the voice

Voice: ElevenLabs, or the free Kokoro script tts_kokoro.py in this folder.
Needs ffmpeg (with libass) and Pillow. Fonts: Inter.
"""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageEnhance, ImageFilter, ImageOps

W, H = 1080, 1920
FPS = 30
SCALE = 2  # composite at 2x so the zoom stays smooth


def _cover(img, w, h, focus=(0.5, 0.5)):
    r = max(w / img.width, h / img.height)
    img = img.resize((round(img.width * r), round(img.height * r)), Image.LANCZOS)
    x = round((img.width - w) * focus[0])
    y = round((img.height - h) * focus[1])
    return img.crop((x, y, x + w, y + h))


def _grade(img):
    """Unify colour across AI art and old photos: slight sepia-teal, lower saturation."""
    img = img.convert("RGB")
    grey = ImageOps.grayscale(img)
    toned = ImageOps.colorize(grey, black=(8, 12, 16), white=(236, 222, 196), mid=(120, 105, 85))
    return Image.blend(img, toned, 0.55)


def _vignette(img, strength=0.55):
    w, h = img.size
    mask = Image.radial_gradient("L").resize((w, h)).point(lambda v: int(255 - v * strength))
    black = Image.new("RGB", (w, h), (0, 0, 0))
    return Image.composite(img, black, mask)


def composite(seg, out_path):
    w, h = W * SCALE, H * SCALE
    paths = seg["image"] if isinstance(seg["image"], list) else [seg["image"]]
    imgs = [_grade(Image.open(p)) for p in paths]
    focus = tuple(seg.get("focus", (0.5, 0.5)))

    if seg.get("mode", "fit") == "cover" and len(imgs) == 1:
        frame = _cover(imgs[0], w, h, focus)
    else:
        bg = _cover(imgs[0], w, h).filter(ImageFilter.GaussianBlur(60))
        frame = ImageEnhance.Brightness(bg).enhance(0.35)
        if len(imgs) == 1:
            fg = imgs[0]
            target_w = round(w * 0.92)
            r = min(target_w / fg.width, (h * 0.62) / fg.height)
            fg = fg.resize((round(fg.width * r), round(fg.height * r)), Image.LANCZOS)
            frame.paste(fg, ((w - fg.width) // 2, (h - fg.height) // 2 - round(h * 0.04)))
        else:
            gap = round(w * 0.02)
            cell_w = (round(w * 0.96) - gap * (len(imgs) - 1)) // len(imgs)
            cell_h = round(cell_w * 1.45)
            x = (w - (cell_w * len(imgs) + gap * (len(imgs) - 1))) // 2
            y = (h - cell_h) // 2 - round(h * 0.04)
            for im in imgs:
                frame.paste(_cover(im, cell_w, cell_h, (0.5, 0.2)), (x, y))
                x += cell_w + gap
    _vignette(frame).save(out_path)


def render_segment(seg, still, out_path):
    dur = seg["end"] - seg["start"]
    frames = max(1, round(dur * FPS))
    amount = 0.10
    if seg.get("zoom", "in") == "in":
        z = f"1+{amount}*on/{frames}"
    else:
        z = f"{1 + amount}-{amount}*on/{frames}"
    vf = (
        f"zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
        f":d={frames}:s={W}x{H}:fps={FPS},format=yuv420p"
    )
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", str(still), "-vf", vf,
         "-frames:v", str(frames), "-c:v", "libx264", "-preset", "medium", "-crf", "18", str(out_path)],
        check=True,
    )


def _ass_time(t):
    t = max(0.0, t)
    h = int(t // 3600)
    m = int(t % 3600 // 60)
    s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def _chunks(words, max_words=3):
    """Group words into short caption chunks, breaking after punctuation."""
    out, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= max_words or w["text"].rstrip().endswith((".", ",", "?", "!", "...")):
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out


def build_ass(words_json, label, out_path):
    words = [
        w for w in json.loads(Path(words_json).read_text())["words"]
        if w.get("type") == "word" and not w["text"].startswith("[")
    ]
    amber = "&H003CA5E6&"  # ASS colours are &HAABBGGRR
    lines = [
        "[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 0", "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
        "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
        "Alignment, MarginL, MarginR, MarginV, Encoding",
        "Style: Cap,Inter,96,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,-1,0,0,0,100,100,1,0,1,7,3,2,70,70,560,1",
        "Style: Label,Inter,40,&H00C8DCE6,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,6,0,1,3,0,8,60,60,140,1",
        "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]
    end_all = words[-1]["end"] + 0.6
    if label:
        lines.append(f"Dialogue: 1,{_ass_time(0)},{_ass_time(end_all)},Label,,0,0,0,,{label.upper()}")

    chunks = _chunks(words)
    for ci, chunk in enumerate(chunks):
        chunk_end = chunks[ci + 1][0]["start"] if ci + 1 < len(chunks) else end_all
        for wi, w in enumerate(chunk):
            start = w["start"]
            end = chunk[wi + 1]["start"] if wi + 1 < len(chunk) else chunk_end
            parts = []
            for wj, x in enumerate(chunk):
                text = x["text"].replace("...", "").upper()
                parts.append(f"{{\\c{amber}}}{text}{{\\c&H00FFFFFF&}}" if wj == wi else text)
            pop = "{\\fscx108\\fscy108\\t(0,90,\\fscx100\\fscy100)}" if wi == 0 else ""
            lines.append(f"Dialogue: 0,{_ass_time(start)},{_ass_time(end)},Cap,,0,0,0,,{pop}{' '.join(parts)}")
    Path(out_path).write_text("\n".join(lines) + "\n")
    return end_all


def main(spec_path):
    spec_path = Path(spec_path).resolve()
    spec = json.loads(spec_path.read_text())
    base = spec_path.parent

    def p(x):
        return str((base / x).resolve())

    for seg in spec["segments"]:
        seg["image"] = [p(i) for i in seg["image"]] if isinstance(seg["image"], list) else p(seg["image"])

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        parts = []
        for i, seg in enumerate(spec["segments"]):
            still = tmp / f"still{i}.png"
            clip = tmp / f"seg{i}.mp4"
            composite(seg, still)
            render_segment(seg, still, clip)
            parts.append(clip)
            print(f"segment {i + 1}/{len(spec['segments'])} done", flush=True)

        concat = tmp / "list.txt"
        concat.write_text("".join(f"file '{c}'\n" for c in parts))
        ass = tmp / "captions.ass"
        build_ass(p(spec["words"]), spec.get("label", ""), ass)
        total = spec["segments"][-1]["end"]

        audio_inputs = ["-i", p(spec["audio"])]
        if spec.get("ambience"):
            audio_inputs += ["-f", "lavfi", "-i", f"anoisesrc=color=brown:amplitude=0.5:duration={total}"]
            afilter = (
                "[2:a]lowpass=f=320,highpass=f=40,volume=0.10,afade=t=in:d=1.5,"
                f"afade=t=out:st={total - 1.5}:d=1.5[amb];"
                "[1:a]loudnorm=I=-14:TP=-1.5:LRA=11[vo];[vo][amb]amix=inputs=2:duration=longest:normalize=0[a]"
            )
        else:
            afilter = "[1:a]loudnorm=I=-14:TP=-1.5:LRA=11[a]"

        out = p(spec["output"])
        Path(out).parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat), *audio_inputs,
             "-filter_complex", f"[0:v]ass={ass}[v];{afilter}",
             "-map", "[v]", "-map", "[a]", "-t", str(total),
             "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
             "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", out],
            check=True,
        )
    print(f"done: {out}")


if __name__ == "__main__":
    main(sys.argv[1])
