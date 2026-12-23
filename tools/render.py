"""Render one vertical short from a spec JSON.

Usage: python3 tools/render.py <spec.json> <source_video> <out.mp4>

Spec keys: name, page ("soccer" or "hockey"), kicker, title, hook [start,end],
pieces [[start,end],...], lines [[start,end,"English caption"],...], credit.
Layout: clip centred full-width over a blurred copy of itself, thin black bars,
Page badge top-left, the spec title in white above the clip, English subtitles under
the clip (no on-video credit; the licence credit goes in the Facebook caption).
kicker/credit stay in the spec but are not drawn. Optional spec key crop
("w:h:x:y") trims pillarbox/edges from the source before scaling.
"""
import json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.path.join(ROOT, "tools", "fonts")
W, H = 1080, 1920
VID_Y, VID_H = 470, 810


def bgr(hexcol, alpha="00"):
    h = hexcol.lstrip("#")
    return f"&H{alpha}{h[4:6]}{h[2:4]}{h[0:2]}".upper()


STYLES = {
    "soccer": {
        "bg": "F1E6CF", "ink": "1B2A4A", "accent": "B3261E",
        "badge": os.path.join(ROOT, "soccer", "badge.png"),
        "follow": "★ FOLLOW FOR MORE CLASSIC FOOTBALL ★",
    },
    # The Barn Tapes brand colours (from the profile photo design).
    "hockey": {
        "bg": "EFE6D2", "ink": "1C2A3A", "accent": "B2272D",
        "badge": os.path.join(ROOT, "hockey", "badge.png"),
        "follow": "★ FOLLOW FOR MORE CLASSIC HOCKEY ★",
    },
}


def ts(t):
    t = max(0, t)
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


def chunks(text, maxc=50):
    parts = [p.strip() for p in re.split(r"(?<=[.,;:!?—])\s+", text) if p.strip()]
    pieces = []
    for p in parts:
        if len(p) <= maxc:
            pieces.append(p); continue
        cur = ""
        for w in p.split():
            if cur and len(cur) + 1 + len(w) > maxc:
                pieces.append(cur); cur = w
            else:
                cur = (cur + " " + w).strip()
        if cur: pieces.append(cur)
    out = []
    for p in pieces:
        if out and len(out[-1]) + 1 + len(p) <= maxc:
            out[-1] += " " + p
        else:
            out.append(p)
    if len(out) > 1 and len(out[-1]) < 14:
        out[-2] += " " + out[-1]; out.pop()
    return out


def fix_audio(src, out):
    """Copy the picture, set loudness to about -14 LUFS with one fixed gain, encode at 256k."""
    e = subprocess.run(["ffmpeg", "-hide_banner", "-i", src, "-vn", "-af",
                        "loudnorm=I=-14:TP=-1.5:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    d = json.loads(e[e.rindex("{"):e.rindex("}") + 1])
    if d["input_i"] == "-inf":
        gain = 0.0
    else:
        gain = min(-14 - float(d["input_i"]), -1.5 - float(d["input_tp"]) + 3)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-map", "0:v", "-map", "0:a",
                    "-af", f"volume={gain:.2f}dB,alimiter=limit=0.84:level=disabled:attack=5:release=80",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
                    "-movflags", "+faststart", out], check=True)


def render(spec, src, out):
    st = STYLES[spec["page"]]
    if not os.path.exists(st["badge"]):
        sys.exit(f"missing watermark {st['badge']}")
    ink, acc = bgr(st["ink"]), bgr(st["accent"])
    segs = [tuple(spec["hook"])] + [tuple(p) for p in spec["pieces"]]
    ch = []
    for s, e, txt in spec["lines"]:
        cs = chunks(txt); tot = sum(len(c) for c in cs); t = s
        for c in cs:
            d = (e - s) * len(c) / tot
            ch.append((t, t + d, c)); t += d
    events, off = [], 0.0
    for a, b in segs:
        for cs_, ce_, c in ch:
            s0, e0 = max(cs_, a), min(ce_ + 0.35, b)
            if e0 - s0 > 0.3:
                events.append((off + s0 - a, off + e0 - a, c))
        off += b - a
    total = off
    if not 3 <= total <= 90:
        sys.exit(f"duration {total:.1f}s outside Facebook Reel limits (3–90s)")
    events.sort(); merged = []
    for ev in events:
        if merged and merged[-1][2] == ev[2] and ev[0] - merged[-1][1] < 0.2:
            merged[-1] = (merged[-1][0], ev[1], ev[2])
        else:
            if merged and ev[0] < merged[-1][1]:
                merged[-1] = (merged[-1][0], ev[0], merged[-1][2])
            merged.append(ev)
    vh = 810                      # 4:3 source scaled to full width
    vy = (H - vh) // 2            # centred band, as in the house reference reel
    cap_y = vy + vh + 60
    ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Title,Alfa Slab One,78,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,0,0,0,0,100,100,1,0,1,5,3,2,60,60,0,1
Style: Cap,Oswald Bold Static,66,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,4,2,8,70,70,{cap_y},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,{ts(0)},{ts(total)},Title,,0,0,0,,{{\\an2\\pos(540,{vy - 52})}}{spec['title']}
"""
    for s, e, c in merged:
        ass += f"Dialogue: 1,{ts(s)},{ts(e)},Cap,,0,0,0,,{c}\n"
    ap = out + ".ass"
    open(ap, "w").write(ass)
    fc, inp = [], []
    for i, (a, b) in enumerate(segs):
        d = b - a
        inp += ["-ss", f"{a:.3f}", "-t", f"{d:.3f}", "-i", src]
        crop = f"crop={spec['crop']}," if spec.get("crop") else ""
        fc.append(f"[{i}:v]setpts=PTS-STARTPTS,{crop}fps=25,scale={W}:{vh}:flags=lanczos,setsar=1[v{i}]")
        fc.append(f"[{i}:a]asetpts=PTS-STARTPTS,aresample=48000:resampler=soxr,aformat=channel_layouts=stereo,afade=t=in:d=0.06,afade=t=out:st={d-0.08:.3f}:d=0.08[a{i}]")
    n = len(segs)
    fc.append("".join(f"[v{i}][a{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=1[vc][ac]")
    fc.append("[vc]split[fg][bgsrc]")
    # Blurred, zoomed copy of the same footage fills the frame behind the clip.
    fc.append(f"[bgsrc]scale=-2:{H},crop={W}:{H},gblur=sigma=42,eq=brightness=-0.05:saturation=0.9[bg]")
    fc.append(f"[bg][fg]overlay=0:{vy}:shortest=1,"
              f"drawbox=x=0:y={vy-22}:w={W}:h=22:color=black:t=fill,"
              f"drawbox=x=0:y={vy+vh}:w={W}:h=28:color=black:t=fill[b1]")
    fc.append(f"[{n}:v]scale=204:204,format=rgba[wm]")
    fc.append(f"[b1][wm]overlay=41:151[b2]")
    fc.append(f"[b2]subtitles={ap}:fontsdir={FONTS},scale=720:1280:flags=lanczos,format=yuv420p[v]")
    # Sound: resample cleanly, then set the level with ONE fixed gain measured over the whole clip.
    # The old single-pass loudnorm rode the volume as it went, which made the first seconds sound rough.
    fc.append("[ac]anull[a]")
    raw = out + ".raw.mov"
    cmd = ["ffmpeg", "-v", "error", "-y", *inp, "-i", st["badge"], "-filter_complex", ";".join(fc),
           "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "25",
           "-maxrate", "1500k", "-bufsize", "3M", "-r", "25", "-c:a", "pcm_s24le", raw]
    subprocess.run(cmd, check=True)
    fix_audio(raw, out)
    os.remove(raw)
    os.remove(ap)
    print(f"built {out} {total:.1f}s {len(merged)} captions")


if __name__ == "__main__":
    spec = json.load(open(sys.argv[1]))
    render(spec, sys.argv[2], sys.argv[3])
