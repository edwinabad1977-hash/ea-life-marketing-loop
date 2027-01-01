#!/usr/bin/env python3
"""Finish a talking-head post: 1080x1920, [TEXT] overlays (cream on navy band), source line, 2-s end card.

Usage: python3 tools/edit_video.py <post-folder> [--speech-seconds S] [--trim S]
Needs <post-folder>/raw.mp4 (lip-synced video) and script.md. Writes final.mp4 and appends to assets.md.
The clip is never trimmed short: the lip-sync model adds pauses, so speech runs to near its end.
Overlay timing is proportional to the spoken words in each [TEXT] block (an estimate, not word-level captions).
"""
import argparse, json, pathlib, re, subprocess
from PIL import Image, ImageDraw, ImageFont

NAVY, GOLD, CREAM = (11, 37, 69), (201, 162, 39), (247, 244, 236)
INTER_B = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
INTER = "/usr/share/fonts/opentype/inter/Inter-Regular.otf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
LICENSE = "Edwin Abad · Licensed insurance agent · CA Lic. #4379917"

ap = argparse.ArgumentParser()
ap.add_argument("folder")
ap.add_argument("--speech-seconds", type=float)
ap.add_argument("--trim", type=float)
a = ap.parse_args()
d = pathlib.Path(a.folder)
script = (d / "script.md").read_text()

segs, cur = [], None
for line in script.splitlines():
    s = line.strip()
    if s.startswith("[TEXT]"):
        cur = {"text": s[6:].strip(), "words": 0}
        segs.append(cur)
    elif cur and s and not s.startswith(("#", "Format", "Source")):
        cur["words"] += len(s.split())
source = next((l.split(":", 1)[1].strip() for l in script.splitlines() if l.startswith("Source on screen")), "")
source = re.sub(r"^\(small\):\s*", "", source)
cta = segs[-1]["text"] if segs else ""


def probe(p):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(p)],
                         capture_output=True, text=True).stdout
    return float(json.loads(out)["format"]["duration"])


raw = d / "raw.mp4"
raw_len = probe(raw)
speech = a.speech_seconds or max(raw_len - 0.3, 1)
trim = a.trim or raw_len
total_words = sum(max(s["words"], 1) for s in segs) or 1


def ts(t):
    h, r = divmod(t, 3600); m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def esc(t):
    return t.replace("{", "(").replace("}", ")").replace("\n", " ")


ass = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "", "[V4+ Styles]",
       "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
       "Style: Band,Inter,64,&H00ECF4F7,&H00ECF4F7,&H00452506,&H00452506,-1,0,0,0,100,100,0,0,3,26,0,2,80,80,520,1",
       "Style: Src,Inter,30,&H00ECF4F7,&H00ECF4F7,&H00452506,&H80452506,0,0,0,0,100,100,0,0,3,10,0,8,60,60,90,1",
       "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
t = 0.0
for s in segs:
    dur = speech * max(s["words"], 1) / total_words
    ass.append(f"Dialogue: 0,{ts(t)},{ts(min(t + dur, trim))},Band,,0,0,0,,{esc(s['text'])}")
    t += dur
if source:
    ass.append(f"Dialogue: 0,{ts(0)},{ts(trim)},Src,,0,0,0,,Source: {esc(source)}")
ass_path = d / "overlay.ass"
ass_path.write_text("\n".join(ass) + "\n")

card = Image.new("RGB", (1080, 1920), NAVY)
dr = ImageDraw.Draw(card)
dr.rectangle([40, 40, 1040, 1880], outline=GOLD, width=4)
f_big, f_mid, f_sm = ImageFont.truetype(SERIF_B, 84), ImageFont.truetype(INTER_B, 44), ImageFont.truetype(INTER, 32)


def wrap(text, font, width):
    lines, line = [], ""
    for w in text.split():
        test = (line + " " + w).strip()
        if dr.textlength(test, font=font) <= width:
            line = test
        else:
            lines.append(line); line = w
    return lines + [line] if line else lines


y = 700
for ln in wrap(cta, f_big, 880):
    dr.text((100, y), ln, font=f_big, fill=CREAM); y += 104
dr.rectangle([100, y + 30, 260, y + 40], fill=GOLD)
dr.text((100, y + 80), "EA Life Solutions", font=f_mid, fill=GOLD)
dr.text((100, 1760), LICENSE, font=f_sm, fill=CREAM)
card.save(d / "endcard.png")

out = d / "final.mp4"
fc = (f"[0:v]trim=0:{trim:.2f},setpts=PTS-STARTPTS,scale=1080:1920:flags=lanczos,setsar=1,ass={ass_path}[v0];"
      f"[0:a]atrim=0:{trim:.2f},asetpts=PTS-STARTPTS[a0];"
      f"[1:v]scale=1080:1920,setsar=1,format=yuv420p,fps=30[v1];anullsrc=r=44100:cl=stereo,atrim=0:2[a1];"
      f"[v0]fps=30,format=yuv420p[v0f];[v0f][a0][v1][a1]concat=n=2:v=1:a=1[v][a]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-loop", "1", "-t", "2", "-i", str(d / "endcard.png"),
                "-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(out)], check=True)
with open(d / "assets.md", "a") as fh:
    fh.write(f"- final.mp4: full raw clip ({trim:.2f}s) + 2s end card, 1080x1920 H.264, [TEXT] overlays timed by word share. tools/edit_video.py\n")
print(out, round(probe(out), 2), "s")
