"""Render one vertical short from a spec JSON.

Usage: python3 tools/render.py <spec.json> <source_video> <out.mp4>

Spec keys: name, page ("soccer" or "hockey"), kicker, title, hook [start,end],
pieces [[start,end],...], lines [[start,end,"English caption"],...], credit.
Style (colours, badge, follow line) comes from STYLES[page].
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
    # Hockey style is filled in once The Barn Tapes logo is in hockey/badge.png.
    "hockey": {
        "bg": "EDE6D6", "ink": "1C1C1C", "accent": "A3201C",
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
    ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Kicker,Oswald Bold Static,40,{acc},{acc},&H00000000,&H00000000,0,0,0,0,100,100,5,0,1,0,0,8,60,60,92,1
Style: Title,Alfa Slab One,82,{ink},{ink},&H00000000,&H00000000,0,0,0,0,100,100,1,0,1,0,0,8,60,60,150,1
Style: Cap,Oswald Bold Static,70,{ink},{ink},&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,8,70,70,1335,1
Style: Credit,Oswald Medium Static,26,{bgr(st['ink'], '40')},{bgr(st['ink'], '40')},&H00000000,&H00000000,0,0,0,0,100,100,1,0,1,0,0,8,60,60,1293,1
Style: Follow,Oswald Bold Static,34,{acc},{acc},&H00000000,&H00000000,0,0,0,0,100,100,4,0,1,0,0,8,60,60,1585,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,{ts(0)},{ts(total)},Kicker,,0,0,0,,{spec['kicker']}
Dialogue: 0,{ts(0)},{ts(total)},Title,,0,0,0,,{{\\an5\\pos(540,292)}}{spec['title']}
Dialogue: 0,{ts(0)},{ts(total)},Credit,,0,0,0,,{spec['credit']}
Dialogue: 0,{ts(0)},{ts(total)},Follow,,0,0,0,,{st['follow']}
"""
    for s, e, c in merged:
        ass += f"Dialogue: 1,{ts(s)},{ts(e)},Cap,,0,0,0,,{c}\n"
    ap = out + ".ass"
    open(ap, "w").write(ass)
    fc, inp = [], []
    for i, (a, b) in enumerate(segs):
        d = b - a
        inp += ["-ss", f"{a:.3f}", "-t", f"{d:.3f}", "-i", src]
        fc.append(f"[{i}:v]setpts=PTS-STARTPTS,fps=25,scale=1080:810:flags=lanczos,setsar=1[v{i}]")
        fc.append(f"[{i}:a]asetpts=PTS-STARTPTS,aresample=48000,afade=t=in:d=0.06,afade=t=out:st={d-0.08:.3f}:d=0.08[a{i}]")
    n = len(segs)
    fc.append("".join(f"[v{i}][a{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=1[vc][ac]")
    fc.append(f"color=c=0x{st['bg']}:s={W}x{H}:r=25:d={total:.3f}[bg]")
    fc.append(f"[bg][vc]overlay=0:{VID_Y}:shortest=1,"
              f"drawbox=x=0:y={VID_Y-8}:w={W}:h=8:color=0x{st['ink']}:t=fill,"
              f"drawbox=x=0:y={VID_Y+VID_H}:w={W}:h=8:color=0x{st['ink']}:t=fill,"
              f"drawbox=x=0:y=1856:w={W}:h=22:color=0x{st['ink']}:t=fill,"
              f"drawbox=x=0:y=1878:w={W}:h=42:color=0x{st['accent']}:t=fill,"
              f"drawbox=x=0:y=0:w={W}:h=30:color=0x{st['accent']}:t=fill[b1]")
    fc.append(f"[{n}:v]scale=176:176,format=rgba,colorchannelmixer=aa=0.93[wm]")
    fc.append(f"[b1][wm]overlay={W-176-22}:{VID_Y+22}[b2]")
    fc.append(f"[b2]subtitles={ap}:fontsdir={FONTS},scale=720:1280:flags=lanczos,format=yuv420p[v]")
    fc.append("[ac]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]")
    cmd = ["ffmpeg", "-v", "error", "-y", *inp, "-i", st["badge"], "-filter_complex", ";".join(fc),
           "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "25",
           "-maxrate", "1500k", "-bufsize", "3M", "-r", "25", "-c:a", "aac", "-b:a", "128k",
           "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)
    os.remove(ap)
    print(f"built {out} {total:.1f}s {len(merged)} captions")


if __name__ == "__main__":
    spec = json.load(open(sys.argv[1]))
    render(spec, sys.argv[2], sys.argv[3])
