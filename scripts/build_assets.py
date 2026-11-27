"""Builds every image in assets/ in a dark (blueprint) and a light (blueline print) version.

GitHub shows README images through a proxy that blocks outside requests, so each SVG carries
its own fonts (subset to the characters it uses) and its own screenshots as base64.

Run from the repo root:  python3 scripts/build_assets.py
"""

from __future__ import annotations

import base64
import html
import io
import re
from functools import lru_cache
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "scripts" / "fonts"
SHOTS = ROOT / "scripts" / "shots"
OUT = ROOT / "assets"

W = 1000

THEMES = {
    "dark": dict(
        bg="#0A2342", panel="#0D2B50", panel2="#123563", line="#E9F1FF", dim="#8FB0DA",
        faint="#46699A", grid="#E9F1FF", ga=0.05, gb=0.1, red="#FF6A3D", amber="#FFC53D",
        mint="#46E3A3", sky="#7CC8FF", lilac="#C7A8FF", on_red="#0A2342", shot_border="#E9F1FF",
    ),
    "light": dict(
        bg="#EEF3FA", panel="#FFFFFF", panel2="#E2EAF6", line="#123C8C", dim="#5272A8",
        faint="#A9BCDB", grid="#123C8C", ga=0.05, gb=0.09, red="#D9431A", amber="#A36A00",
        mint="#0B8A57", sky="#1D6CCF", lilac="#6A45C8", on_red="#FFFFFF", shot_border="#123C8C",
    ),
}

FACES = {
    "Display": ("Archivo-VF.ttf", {"wght": 800, "wdth": 125}),
    "Text": ("Archivo-VF.ttf", {"wght": 500, "wdth": 100}),
    "TextBold": ("Archivo-VF.ttf", {"wght": 700, "wdth": 100}),
    "Mono": ("MartianMono-VF.ttf", {"wght": 400, "wdth": 87.5}),
    "MonoBold": ("MartianMono-VF.ttf", {"wght": 650, "wdth": 87.5}),
    "Hand": ("Caveat-VF.woff2", {"wght": 600}),
}


@lru_cache(maxsize=None)
def instance(face: str) -> bytes:
    file, axes = FACES[face]
    font = TTFont(FONTS / file)
    font = instantiateVariableFont(font, axes)
    font.flavor = None
    buf = io.BytesIO()
    font.save(buf)
    return buf.getvalue()


def woff2(face: str, chars: str) -> str:
    font = TTFont(io.BytesIO(instance(face)))
    options = subset.Options()
    options.flavor = "woff2"
    options.layout_features = ["kern", "liga", "calt", "tnum"]
    options.name_IDs = [0, 1, 2, 13, 14]
    sub = subset.Subsetter(options)
    sub.populate(text=chars + " ")
    sub.subset(font)
    buf = io.BytesIO()
    font.flavor = "woff2"
    font.save(buf)
    return base64.b64encode(buf.getvalue()).decode()


def esc(text: str) -> str:
    return html.escape(text, quote=True)


class Doc:
    """One SVG for one theme. Text helpers record which characters each font needs."""

    def __init__(self, c: dict, w: int, h: int):
        self.c, self.w, self.h = c, w, h
        self.parts: list[str] = []
        self.used: dict[str, set[str]] = {}
        self.css: list[str] = []

    def add(self, *parts: str) -> None:
        self.parts.extend(parts)

    def text(self, x, y, s, face="Text", size=16, fill=None, anchor="start", extra="", ls=0, opacity=1):
        self.used.setdefault(face, set()).update(s)
        fill = fill or self.c["line"]
        spacing = f' letter-spacing="{ls}"' if ls else ""
        op = f' opacity="{opacity}"' if opacity != 1 else ""
        self.add(
            f'<text x="{x}" y="{y}" font-family="{face}" font-size="{size}" fill="{fill}" '
            f'text-anchor="{anchor}"{spacing}{op} {extra}>{esc(s)}</text>'
        )

    def lines(self, x, y, rows, lh, **kw):
        for i, row in enumerate(rows):
            self.text(x, y + i * lh, row, **kw)

    def render(self) -> str:
        faces = "".join(
            f"@font-face{{font-family:'{face}';src:url(data:font/woff2;base64,{woff2(face, ''.join(sorted(chars)))}) format('woff2')}}"
            for face, chars in self.used.items()
        )
        css = faces + "".join(self.css) + "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}">'
            f"<style>{css}</style>{''.join(self.parts)}</svg>"
        )


def build(name: str, w: int, h: int, draw) -> None:
    for theme, c in THEMES.items():
        doc = Doc(c, w, h)
        draw(doc, c)
        (OUT / f"{name}-{theme}.svg").write_text(doc.render(), encoding="utf-8")
    print(name)


def sheet(d: Doc, c: dict, w: int, h: int, frame=True, r=0) -> None:
    pid = f"g{w}x{h}"
    d.add(
        f'<defs><pattern id="{pid}s" width="20" height="20" patternUnits="userSpaceOnUse">'
        f'<path d="M20 0H0V20" fill="none" stroke="{c["grid"]}" stroke-opacity="{c["ga"]}" stroke-width="1"/></pattern>'
        f'<pattern id="{pid}b" width="100" height="100" patternUnits="userSpaceOnUse">'
        f'<path d="M100 0H0V100" fill="none" stroke="{c["grid"]}" stroke-opacity="{c["gb"]}" stroke-width="1"/></pattern></defs>'
        f'<rect width="{w}" height="{h}" rx="{r}" fill="{c["bg"]}"/>'
        f'<rect width="{w}" height="{h}" rx="{r}" fill="url(#{pid}s)"/><rect width="{w}" height="{h}" rx="{r}" fill="url(#{pid}b)"/>'
    )
    if frame:
        d.add(
            f'<rect x="8" y="8" width="{w - 16}" height="{h - 16}" fill="none" stroke="{c["line"]}" stroke-opacity=".55" stroke-width="1.5"/>'
            f'<rect x="14" y="14" width="{w - 28}" height="{h - 28}" fill="none" stroke="{c["line"]}" stroke-opacity=".25" stroke-width="1"/>'
        )


def jpeg_b64(path: Path, size: tuple[int, int], crop: tuple[int, int, int, int] | None = None, quality=78) -> str:
    im = Image.open(path).convert("RGB")
    if crop:
        im = im.crop(crop)
    im = im.resize(size, Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=quality, optimize=True, progressive=True)
    return base64.b64encode(buf.getvalue()).decode()


def browser(d: Doc, c: dict, x, y, w, h, url: str, image_b64: str | None = None, inner=None) -> None:
    bar = 26
    clip = f"clip{x}_{y}"
    d.add(
        f'<g transform="translate({x},{y})">'
        f'<clipPath id="{clip}"><rect width="{w}" height="{h}" rx="8"/></clipPath>'
        f'<g clip-path="url(#{clip})"><rect width="{w}" height="{h}" fill="{c["panel"]}"/>'
        f'<rect width="{w}" height="{bar}" fill="{c["panel2"]}"/>'
        + "".join(f'<circle cx="{14 + i * 13}" cy="{bar / 2}" r="3.6" fill="{c["faint"]}"/>' for i in range(3))
    )
    d.text(56, bar / 2 + 4, url, face="Mono", size=11, fill=c["dim"])
    if image_b64:
        d.add(f'<image x="0" y="{bar}" width="{w}" height="{h - bar}" preserveAspectRatio="xMidYMin slice" href="data:image/jpeg;base64,{image_b64}"/>')
    if inner:
        inner(bar)
    d.add(f'</g><rect width="{w}" height="{h}" rx="8" fill="none" stroke="{c["shot_border"]}" stroke-opacity=".6" stroke-width="1.5"/></g>')


def typing(width: float, chars: int, dur: float, typed_by: float, hold_until: float = 1.0) -> str:
    """A SMIL animation that reveals a clip one character at a time, holds, then clears."""
    values, times = [], []
    for i in range(chars + 1):
        values.append(f"{width * i / chars:.1f}")
        times.append(f"{typed_by * i / chars:.3f}")
    if hold_until < 1:
        values.append("0")
        times.append(f"{hold_until:.3f}")
    return (f'<animate attributeName="width" values="{";".join(values)}" keyTimes="{";".join(times)}" '
            f'dur="{dur}s" calcMode="discrete" repeatCount="indefinite"/>')


def led(d: Doc, c: dict, x, y, color=None) -> None:
    color = color or c["mint"]
    d.css.append("@keyframes led{0%,100%{opacity:1}50%{opacity:.25}}.led{animation:led 1.8s ease-in-out infinite}")
    d.add(f'<circle cx="{x}" cy="{y}" r="9" fill="{color}" opacity=".18" class="led"/><circle cx="{x}" cy="{y}" r="4.5" fill="{color}"/>')


# Header ---------------------------------------------------------------------------------------

NODES = [
    ("BROWSER", "Next.js · React", 40, 248),
    ("API", "FastAPI · NestJS · Fastify", 222, 248),
    ("QUEUE", "Redis · BullMQ · Celery", 404, 248),
    ("WORKERS", "Playwright · ffmpeg", 586, 248),
    ("POSTGRES", "Supabase · row level security", 222, 352),
    ("LLM", "Claude · OpenAI", 586, 352),
    ("STORAGE", "S3 · signed URLs", 768, 248),
]
NODE_W, NODE_H = 158, 58


def header(d: Doc, c: dict) -> None:
    w, h = W, 470
    sheet(d, c, w, h)
    # zone markers along the border, like a drawing sheet
    for i in range(1, 9):
        x = 14 + (w - 28) * (i - 0.5) / 8
        d.text(x, 12, str(i), face="Mono", size=8, fill=c["dim"], anchor="middle", extra='dominant-baseline="middle"')
    for i, letter in enumerate("ABCD"):
        y = 14 + (h - 28) * (i + 0.5) / 4
        d.text(11, y + 3, letter, face="Mono", size=8, fill=c["dim"], anchor="middle")

    d.text(44, 54, "SHEET A-01   GENERAL ARRANGEMENT", face="MonoBold", size=12, fill=c["dim"], ls=1)
    d.text(44, 128, "Masab Farooque", face="Display", size=58, fill=c["line"], ls=-1.5)
    d.lines(46, 166, ["Full stack engineer in Islamabad. Web apps, AI systems and data",
                      "pipelines, from the first database table to the last deploy."], 26, face="Text", size=19, fill=c["dim"])

    # title block
    tx, ty, tw, th = 712, 30, 258, 128
    d.add(f'<rect x="{tx}" y="{ty}" width="{tw}" height="{th}" fill="{c["panel"]}" stroke="{c["line"]}" stroke-opacity=".6"/>')
    rows = [("DRAWN BY", "M. FAROOQUE"), ("LOCATION", "ISLAMABAD, PK"), ("TIME ZONE", "UTC+5"), ("FULL TIME", "SINCE 2023")]
    for i, (k, v) in enumerate(rows):
        y = ty + i * 32
        if i:
            d.add(f'<line x1="{tx}" y1="{y}" x2="{tx + tw}" y2="{y}" stroke="{c["line"]}" stroke-opacity=".25"/>')
        d.text(tx + 12, y + 20, k, face="Mono", size=10, fill=c["dim"], ls=0.5)
        d.text(tx + tw - 12, y + 20, v, face="MonoBold", size=11, fill=c["line"], anchor="end")

    # shipping boundary
    d.add(f'<rect x="206" y="226" width="556" height="200" rx="6" fill="none" stroke="{c["line"]}" stroke-opacity=".35" stroke-dasharray="6 6"/>')
    d.text(748, 418, "DOCKER · CADDY · GITHUB ACTIONS", face="Mono", size=10, fill=c["dim"], ls=1, anchor="end")

    def mid(node, side):
        _, _, x, y = node
        return {"r": (x + NODE_W, y + NODE_H / 2), "l": (x, y + NODE_H / 2), "b": (x + NODE_W / 2, y + NODE_H), "t": (x + NODE_W / 2, y)}[side]

    n = {node[0]: node for node in NODES}
    wires = [
        (mid(n["BROWSER"], "r"), mid(n["API"], "l")),
        (mid(n["API"], "r"), mid(n["QUEUE"], "l")),
        (mid(n["QUEUE"], "r"), mid(n["WORKERS"], "l")),
        (mid(n["WORKERS"], "r"), mid(n["STORAGE"], "l")),
        (mid(n["API"], "b"), mid(n["POSTGRES"], "t")),
        (mid(n["WORKERS"], "b"), mid(n["LLM"], "t")),
    ]
    for (x1, y1), (x2, y2) in wires:
        d.add(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c["line"]}" stroke-opacity=".7" stroke-width="1.5"/>')
        d.add(f'<circle cx="{x2}" cy="{y2}" r="3" fill="{c["line"]}"/>')

    for name, note, x, y in NODES:
        d.add(f'<rect x="{x}" y="{y}" width="{NODE_W}" height="{NODE_H}" rx="4" fill="{c["panel"]}" stroke="{c["line"]}" stroke-width="1.5"/>')
        d.text(x + 12, y + 24, name, face="MonoBold", size=12, fill=c["line"], ls=1)
        d.text(x + 12, y + 44, note, face="Mono", size=9.5, fill=c["dim"])

    # packets riding the wires
    paths = [
        f"M{mid(n['BROWSER'], 'r')[0]} 277 H{mid(n['API'], 'l')[0]}",
        f"M{mid(n['API'], 'r')[0]} 277 H{mid(n['QUEUE'], 'l')[0]}",
        f"M{mid(n['QUEUE'], 'r')[0]} 277 H{mid(n['WORKERS'], 'l')[0]}",
        f"M{mid(n['WORKERS'], 'r')[0]} 277 H{mid(n['STORAGE'], 'l')[0]}",
        f"M301 306 V352",
        f"M665 306 V352",
    ]
    for i, p in enumerate(paths):
        color = c["amber"] if i < 4 else c["red"]
        for k in range(2):
            begin = round(i * 0.45 + k * 1.1, 2)
            d.add(
                f'<circle r="3.5" fill="{color}"><animateMotion dur="2.2s" begin="{begin}s" repeatCount="indefinite" path="{p}"/>'
                f'<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.1;.85;1" dur="2.2s" begin="{begin}s" repeatCount="indefinite"/></circle>'
            )

    # redline note
    d.add(f'<path d="M150 360 C 140 340, 128 326, 116 314" fill="none" stroke="{c["red"]}" stroke-width="2"/>'
          f'<path d="M114 324 L115 313 L125 316" fill="none" stroke="{c["red"]}" stroke-width="2"/>')
    d.lines(44, 362, ["every box on", "this sheet,", "built by me"], 25, face="Hand", size=26, fill=c["red"])
    led(d, c, 950, 446)
    d.text(934, 450, "ONLINE", face="MonoBold", size=10, fill=c["mint"], anchor="end", ls=1)


# Ledger -------------------------------------------------------------------------------------

LEDGER = [("195+", "orders delivered"), ("100+", "clients"), ("5.0", "average rating"), ("2023", "full time since"), ("L2", "Fiverr seller level")]


def ledger(d: Doc, c: dict) -> None:
    w, h = W, 118
    sheet(d, c, w, h, frame=False)
    d.add(f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" fill="none" stroke="{c["line"]}" stroke-opacity=".45"/>')
    d.css.append("@keyframes rise{from{opacity:0;transform:translateY(22px)}to{opacity:1;transform:none}}.rise{animation:rise .9s cubic-bezier(.2,.8,.2,1) both}")
    cw = w / len(LEDGER)
    for i, (num, label) in enumerate(LEDGER):
        x = i * cw
        if i:
            d.add(f'<line x1="{x}" y1="18" x2="{x}" y2="{h - 18}" stroke="{c["line"]}" stroke-opacity=".25"/>')
        d.add(f'<g class="rise" style="animation-delay:{0.15 + i * 0.12}s">')
        d.text(x + 26, 66, num, face="Display", size=40, fill=c["amber"], ls=-1)
        d.add("</g>")
        d.text(x + 27, 92, label.upper(), face="Mono", size=10.5, fill=c["dim"], ls=0.8)


# Section heads --------------------------------------------------------------------------------

SECTIONS = {
    "now-shipping": ("A", "Now shipping", "urltoreel.com, built and run on my own"),
    "the-work": ("B", "The work", "click a sheet to open the live project"),
    "pick-your-problem": ("C", "Pick your problem", "each one opens an email with the questions filled in"),
    "general-notes": ("D", "General notes", "how a project with me usually goes"),
    "the-toolbox": ("E", "The toolbox", "what I reach for, and why"),
    "307-am": ("F", "3:07 am", "a short game about a quiet outage"),
    "side-quest": ("G", "Side quest", "before client work there were game jams"),
    "the-wall": ("H", "The wall", "leave your avatar, a bot does the rest"),
    "say-hi": ("I", "Say hi", "email is the quickest way"),
}


def section(key: str):
    letter, title, hint = SECTIONS[key]
    number = list(SECTIONS).index(key) + 1

    def draw(d: Doc, c: dict) -> None:
        w, h = W, 96
        d.add(f'<rect width="{w}" height="{h}" fill="none"/>')
        cx, cy, r = 40, 48, 28
        d.add(
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{c["bg"]}" stroke="{c["line"]}" stroke-width="1.8"/>'
            f'<line x1="{cx - r}" y1="{cy}" x2="{cx + r}" y2="{cy}" stroke="{c["line"]}" stroke-width="1.2"/>'
            f'<path d="M{cx + r - 2} {cy - 10} L{cx + r + 14} {cy} L{cx + r - 2} {cy + 10} Z" fill="{c["red"]}"/>'
        )
        d.text(cx, cy - 7, letter, face="MonoBold", size=17, fill=c["line"], anchor="middle")
        d.text(cx, cy + 20, f"0{number}", face="Mono", size=11, fill=c["dim"], anchor="middle")
        d.text(100, 58, title, face="Display", size=34, fill=c["line"], ls=-0.8)
        d.text(w - 4, 56, hint, face="Mono", size=12, fill=c["dim"], anchor="end")
        d.add(f'<line x1="100" y1="78" x2="{w}" y2="78" stroke="{c["line"]}" stroke-opacity=".35"/>'
              f'<line x1="100" y1="78" x2="190" y2="78" stroke="{c["red"]}" stroke-width="3"/>')

    return draw


# UrlToReel --------------------------------------------------------------------------------------

REEL_FRAMES = [
    ["nx-nami-0-02.jpg", "nx-nami-0-15.jpg", "nx-nami-0-18.jpg"],
    ["nx-orbe-1-02.jpg", "nx-orbe-1-05.jpg", "nx-orbe-1-08.jpg"],
    ["nx-orbe-2-02.jpg", "nx-orbe-2-07.jpg", "nx-orbe-2-18.jpg"],
    ["nx-tidewell-2-02.jpg", "nx-tidewell-3-02.jpg", "nx-tidewell-3-10.jpg"],
]


@lru_cache(maxsize=None)
def reel_b64(name: str) -> str:
    return jpeg_b64(SHOTS / "reels" / name, (180, 320), quality=74)


def urltoreel(d: Doc, c: dict) -> None:
    w, h = W, 520
    sheet(d, c, w, h)
    led(d, c, 52, 56)
    d.text(70, 60, "LIVE   URLTOREEL.COM   MY OWN PRODUCT", face="MonoBold", size=12, fill=c["mint"], ls=1)
    d.text(44, 128, "UrlToReel", face="Display", size=56, fill=c["line"], ls=-1.5)
    d.lines(46, 170, ["Paste a website link, get 4 short promo", "videos made from that site. Its headlines,",
                      "photos, prices and colours, cut to music."], 27, face="Text", size=20, fill=c["line"])
    facts = [("4", "takes from every link, each opening differently"), ("7", "sizes, from a 9:16 reel to widescreen"), ("1", "person building and running all of it")]
    for i, (k, v) in enumerate(facts):
        y = 282 + i * 36
        d.text(46, y, k, face="Display", size=20, fill=c["amber"])
        d.text(84, y - 1, v, face="Text", size=16, fill=c["dim"])
    stack = ["Next.js", "Fastify", "BullMQ", "Postgres", "Redis", "headless Chrome", "canvas", "ffmpeg", "Docker"]
    x, y = 46, 418
    for item in stack:
        tw = 13 + len(item) * 7.6
        if x + tw > 440:
            x, y = 46, y + 34
        d.add(f'<rect x="{x}" y="{y - 18}" width="{tw}" height="26" rx="13" fill="none" stroke="{c["line"]}" stroke-opacity=".45"/>')
        d.text(x + tw / 2, y, item, face="Mono", size=11, fill=c["line"], anchor="middle")
        x += tw + 8

    d.css.append(
        "@keyframes fb{0%,30%{opacity:0}34%,63%{opacity:1}67%,100%{opacity:0}}"
        "@keyframes fc{0%,63%{opacity:0}67%,96%{opacity:1}100%{opacity:0}}"
        ".fb{animation:fb 9s infinite}.fc{animation:fc 9s infinite}"
    )
    pw, ph = 112, 199
    for i, frames in enumerate(REEL_FRAMES):
        px = 486 + i * 124
        py = 150 + (0 if i % 2 == 0 else 34)
        clip = f"reel{i}"
        delay = f"animation-delay:-{i * 2.1}s"
        d.add(
            f'<rect x="{px - 6}" y="{py - 6}" width="{pw + 12}" height="{ph + 12}" rx="18" fill="{c["panel"]}" stroke="{c["line"]}" stroke-width="1.5"/>'
            f'<clipPath id="{clip}"><rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="12"/></clipPath><g clip-path="url(#{clip})">'
            f'<image x="{px}" y="{py}" width="{pw}" height="{ph}" href="data:image/jpeg;base64,{reel_b64(frames[0])}"/>'
            f'<image class="fb" style="{delay}" x="{px}" y="{py}" width="{pw}" height="{ph}" href="data:image/jpeg;base64,{reel_b64(frames[1])}"/>'
            f'<image class="fc" style="{delay}" x="{px}" y="{py}" width="{pw}" height="{ph}" href="data:image/jpeg;base64,{reel_b64(frames[2])}"/></g>'
        )
        d.text(px + pw / 2, py + ph + 30, f"TAKE {i + 1}", face="Mono", size=10, fill=c["dim"], anchor="middle", ls=1)
    # the link going in
    d.add(f'<rect x="486" y="70" width="484" height="44" rx="10" fill="{c["panel"]}" stroke="{c["line"]}" stroke-opacity=".6"/>')
    d.text(502, 98, "https://", face="Mono", size=13, fill=c["dim"])
    d.add(f'<clipPath id="typing"><rect x="572" y="80" width="150" height="26">{typing(150, 15, 6, 0.35, 0.9)}</rect></clipPath>')
    d.add('<g clip-path="url(#typing)">')
    d.text(572, 98, "yourwebsite.com", face="Mono", size=13, fill=c["line"])
    d.add("</g>")
    d.add(f'<rect x="842" y="78" width="120" height="28" rx="8" fill="{c["red"]}"/>')
    d.text(902, 97, "Make reels", face="TextBold", size=13, fill=c["on_red"], anchor="middle")
    d.text(486, 486, "four takes, four different openings", face="Hand", size=24, fill=c["red"])


# Work cards -------------------------------------------------------------------------------------

def firstdeal(d: Doc, c: dict) -> None:
    w, h = W, 380
    sheet(d, c, w, h)
    d.text(44, 56, "SHEET B-01   NL · BE · DE   LIVE", face="MonoBold", size=12, fill=c["dim"], ls=1)
    d.text(44, 112, "FirstDeal", face="Display", size=44, fill=c["line"], ls=-1)
    d.lines(46, 152, ["Watches Marktplaats, 2dehands.be and", "Kleinanzeigen, and pings car traders on",
                      "Telegram the moment a matching car is listed."], 26, face="Text", size=18, fill=c["line"])
    facts = [("3", "marketplaces scraped side by side"), ("3", "Stripe plans, referrals, admin"), ("PWA", "installs on a phone like an app")]
    for i, (k, v) in enumerate(facts):
        y = 262 + i * 30
        d.text(46, y, k, face="Display", size=17, fill=c["amber"])
        d.text(112, y - 1, v, face="Text", size=15, fill=c["dim"])
    d.text(46, 350, "NEXT.JS · FASTAPI · CELERY · POSTGRESQL · REDIS · STRIPE", face="Mono", size=10.5, fill=c["dim"], ls=0.5)
    shot = jpeg_b64(SHOTS / "firstdeal.jpg", (960, 600))
    browser(d, c, 478, 44, 492, 300, "firstdeal.nl", shot)


def small_card(d: Doc, c: dict, sheet_no: str, status: str, name: str, rows: list[str], stack: str, visual) -> None:
    w, h = 500, 420
    sheet(d, c, w, h)
    visual(d, c)
    d.text(30, 306, f"SHEET {sheet_no}   {status}", face="MonoBold", size=11, fill=c["dim"], ls=1)
    d.text(30, 342, name, face="Display", size=26, fill=c["line"], ls=-0.6)
    d.lines(31, 368, rows, 21, face="Text", size=15, fill=c["dim"])
    d.text(31, 404 if len(rows) < 2 else 408, stack, face="Mono", size=9.5, fill=c["dim"], ls=0.4)


def hice_visual(d: Doc, c: dict) -> None:
    def inner(bar):
        d.add(f'<rect x="18" y="{bar + 20}" width="404" height="40" rx="8" fill="{c["bg"]}" stroke="{c["line"]}" stroke-opacity=".5"/>')
        d.css.append("@keyframes hrow{0%,45%{opacity:0;transform:translateY(8px)}55%,95%{opacity:1;transform:none}100%{opacity:0}}.hrow{animation:hrow 7s infinite}")
        d.add(f'<clipPath id="hc"><rect x="30" y="{bar + 26}" width="300" height="28">{typing(300, 29, 7, 0.4)}</rect></clipPath><g clip-path="url(#hc)">')
        d.text(32, bar + 45, "give Sara 6 hours for Tuesday", face="Mono", size=12.5, fill=c["line"])
        d.add("</g>")
        cols = ["NAME", "DAY", "HOURS", "STATUS"]
        for j, col in enumerate(cols):
            d.text(30 + j * 100, bar + 92, col, face="Mono", size=9.5, fill=c["dim"], ls=0.6)
        rows = [("Imran", "Mon", "8h", "logged"), ("Ayesha", "Mon", "7h", "logged")]
        for i, row in enumerate(rows):
            for j, val in enumerate(row):
                d.text(30 + j * 100, bar + 120 + i * 28, val, face="Text", size=13, fill=c["line"])
        d.add(f'<g class="hrow"><rect x="18" y="{bar + 158}" width="404" height="30" rx="6" fill="{c["mint"]}" fill-opacity=".16" stroke="{c["mint"]}" stroke-opacity=".7"/>')
        for j, val in enumerate(("Sara", "Tue", "6h", "just now")):
            d.text(30 + j * 100, bar + 178, val, face="TextBold", size=13, fill=c["mint"])
        d.add("</g>")
        d.text(422, bar + 220, "only this company's rows are visible", face="Mono", size=9.5, fill=c["dim"], anchor="end")

    browser(d, c, 30, 26, 440, 254, "app.hice.ai", inner=inner)


def shot_visual(file: str, url: str, crop=None):
    def draw(d: Doc, c: dict) -> None:
        browser(d, c, 30, 26, 440, 254, url, jpeg_b64(SHOTS / file, (880, 508), crop=crop))

    return draw


def validator_visual(d: Doc, c: dict) -> None:
    def inner(bar):
        cols = [("TITLE", 104), ("ARTIST", 92), ("ISRC", 122), ("DATE", 92)]
        x0, y0 = 16, bar + 18
        x = x0
        for name, cw in cols:
            d.text(x + 8, y0 + 14, name, face="Mono", size=9.5, fill=c["dim"], ls=0.6)
            x += cw
        data = [
            ("Neend", "Hasan R.", "PKA412600031", "2026-03-01"),
            ("Raat Ki Rani", "Hasan R.", "", "2026-03-01"),
            ("Saahil", "feat. Mina", "PKA412600033", "03/01/26"),
            ("Saahil", "feat. Mina", "PKA412600033", "2026-03-01"),
        ]
        bad = {(1, 2): "missing ISRC", (2, 3): "date format", (3, 0): "duplicate row"}
        for r, row in enumerate(data):
            y = y0 + 26 + r * 34
            x = x0
            d.add(f'<line x1="{x0}" y1="{y}" x2="{x0 + 408}" y2="{y}" stroke="{c["line"]}" stroke-opacity=".18"/>')
            for ci, (val, (_, cw)) in enumerate(zip(row, cols)):
                if (r, ci) in bad:
                    full = ci == 0
                    bw = 408 if full else cw - 6
                    d.add(f'<rect x="{x + 2}" y="{y + 4}" width="{bw}" height="26" rx="4" fill="{c["red"]}" fill-opacity=".14" stroke="{c["red"]}" stroke-width="1.4"/>')
                d.text(x + 8, y + 22, val or "?", face="Text", size=12, fill=c["red"] if (r, ci) in bad and not val else c["line"])
                x += cw
        d.css.append("@keyframes scan{0%{transform:translateY(0)}100%{transform:translateY(136px)}}.scan{animation:scan 3.2s ease-in-out infinite alternate}")
        d.add(f'<rect class="scan" x="{x0}" y="{y0 + 26}" width="408" height="2" fill="{c["amber"]}" opacity=".9"/>')
        d.add(f'<rect x="296" y="{bar + 186}" width="130" height="28" rx="14" fill="{c["red"]}"/>')
        d.text(361, bar + 205, "3 issues found", face="TextBold", size=12, fill=c["on_red"], anchor="middle")

    browser(d, c, 30, 26, 440, 254, "release-check.csv", inner=inner)


def nda(d: Doc, c: dict) -> None:
    w, h = W, 76
    d.add(f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="6" fill="none" stroke="{c["line"]}" stroke-opacity=".5" stroke-dasharray="6 6"/>')
    for i in range(6):
        d.add(f'<rect x="{30 + i * 34}" y="26" width="24" height="24" rx="3" fill="{c["line"]}" fill-opacity="{0.08 + i * 0.03}"/>')
    d.text(250, 44, "Plus a good number of projects I can't show here, because they're under NDA.", face="Text", size=17, fill=c["dim"])


# Toolbox ----------------------------------------------------------------------------------------

TOOLBOX = [
    ("SCREENS", "amber", ["Next.js", "React", "TypeScript", "Tailwind", "Framer Motion"], "quick to build, easy for the next developer"),
    ("APIS", "red", ["FastAPI", "NestJS", "Fastify", "Express"], "FastAPI when Python or AI is involved"),
    ("DATA", "sky", ["PostgreSQL", "Supabase", "Redis", "MongoDB"], "Postgres unless there's a reason not to"),
    ("SLOW WORK", "lilac", ["Celery", "BullMQ", "cron"], "scraping, video, email, reports, off the request"),
    ("AI", "mint", ["Claude", "OpenAI", "LangChain", "Hugging Face"], "model picked by testing on your data"),
    ("THE WEB", "amber", ["Playwright", "Puppeteer", "Selenium", "BeautifulSoup"], "a full browser only when the site needs one"),
    ("SHIPPING", "red", ["Docker", "Caddy", "GitHub Actions", "Vercel", "DigitalOcean"], "same setup on my laptop and the server"),
]


def toolbox(d: Doc, c: dict) -> None:
    rh = 62
    w, h = W, 40 + len(TOOLBOX) * rh + 16
    sheet(d, c, w, h)
    d.text(44, 44, "LAYER", face="Mono", size=10, fill=c["dim"], ls=1)
    d.text(196, 44, "TOOLS", face="Mono", size=10, fill=c["dim"], ls=1)
    d.text(w - 40, 44, "WHY", face="Mono", size=10, fill=c["dim"], ls=1, anchor="end")
    for i, (layer, color, tools, why) in enumerate(TOOLBOX):
        y = 56 + i * rh
        col = c[color]
        d.add(f'<line x1="30" y1="{y}" x2="{w - 30}" y2="{y}" stroke="{c["line"]}" stroke-opacity=".18"/>')
        d.add(f'<rect x="30" y="{y + 16}" width="5" height="30" rx="2" fill="{col}"/>')
        d.text(46, y + 37, layer, face="MonoBold", size=12, fill=col, ls=1)
        x = 196
        for tool in tools:
            tw = 16 + len(tool) * 7.5
            d.add(f'<rect x="{x}" y="{y + 15}" width="{tw}" height="32" rx="6" fill="{c["panel"]}" stroke="{col}" stroke-opacity=".7"/>')
            d.text(x + tw / 2, y + 36, tool, face="TextBold", size=12.5, fill=c["line"], anchor="middle")
            x += tw + 8
        d.text(w - 40, y + 36, why, face="Mono", size=10.5, fill=c["dim"], anchor="end")


# 3:07 am incident chart -------------------------------------------------------------------------

def incident(d: Doc, c: dict) -> None:
    w, h = W, 300
    sheet(d, c, w, h)
    d.text(44, 52, "ALERTS SENT PER MINUTE   CAR ALERT SYSTEM", face="MonoBold", size=12, fill=c["dim"], ls=1)
    left, right, top, bottom = 70, 960, 80, 236
    vals = [14, 18, 11, 22, 17, 25, 19, 16, 23, 20, 27, 18, 21, 15, 24, 19, 22, 17, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
    step = (right - left) / (len(vals) - 1)
    pts = [(left + i * step, bottom - v / 30 * (bottom - top)) for i, v in enumerate(vals)]
    path = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    for g in range(4):
        y = bottom - g * (bottom - top) / 3
        d.add(f'<line x1="{left}" y1="{y}" x2="{right}" y2="{y}" stroke="{c["line"]}" stroke-opacity=".14"/>')
        d.text(left - 12, y + 4, str(g * 10), face="Mono", size=10, fill=c["dim"], anchor="end")
    d.css.append("@keyframes draw{from{stroke-dashoffset:1400}to{stroke-dashoffset:0}}.draw{stroke-dasharray:1400;animation:draw 2.6s ease-out .2s both}")
    area = path + f" L{right} {bottom} L{left} {bottom} Z"
    d.add(f'<path d="{area}" fill="{c["amber"]}" fill-opacity=".08"/>')
    d.add(f'<path class="draw" d="{path}" fill="none" stroke="{c["amber"]}" stroke-width="2.5" stroke-linejoin="round"/>')
    cut = pts[18][0]
    d.add(f'<line x1="{cut}" y1="{top - 10}" x2="{cut}" y2="{bottom}" stroke="{c["red"]}" stroke-width="2" stroke-dasharray="5 5"/>')
    d.text(cut + 10, top + 4, "3:07 am", face="Hand", size=26, fill=c["red"])
    d.text(cut + 10, top + 26, "alerts stop. nothing errors.", face="Hand", size=22, fill=c["red"])
    for i, label in enumerate(["2:49", "2:55", "3:01", "3:07", "3:13", "3:19"]):
        x = left + i * (right - left) / 5
        d.text(x, bottom + 22, label, face="Mono", size=10, fill=c["dim"], anchor="middle")
    chips = [("0 errors", c["mint"]), ("0 crashes", c["mint"]), ("servers green", c["mint"]), ("0 cars found", c["red"])]
    x = 70
    for label, col in chips:
        tw = 22 + len(label) * 7.4
        d.add(f'<rect x="{x}" y="266" width="{tw}" height="24" rx="12" fill="{col}" fill-opacity=".14" stroke="{col}" stroke-opacity=".7"/>')
        d.text(x + tw / 2, 282, label, face="Mono", size=10.5, fill=col, anchor="middle")
        x += tw + 10


# Trophies -----------------------------------------------------------------------------------------

TROPHY = [
    "....XXXXXX....",
    "XXXXXXXXXXXXXX",
    "X.XXXXXXXXXX.X",
    "X.XXXXXXXXXX.X",
    ".XXXXXXXXXXXX.",
    "...XXXXXXXX...",
    ".....XXXX.....",
    "......XX......",
    "......XX......",
    "....XXXXXX....",
    "...XXXXXXXX...",
]

AWARDS = [
    ("BEST MECHANICS", "Rookie Game Jam 2022", "Mindstorm Studios picked it", "for incubation", "amber"),
    ("RUNNER-UP", "Developers Game Jam 2.0", "", "", "sky"),
    ("SPECIAL AWARD", "Epiphany Games, 2020", "", "", "red"),
]


def trophies(d: Doc, c: dict) -> None:
    w, h = W, 270
    sheet(d, c, w, h)
    d.css.append("@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-6px)}}.bob{animation:bob 3s ease-in-out infinite}")
    cw = w / 3
    for i, (title, event, note1, note2, color) in enumerate(AWARDS):
        px = 7
        ox = i * cw + cw / 2 - len(TROPHY[0]) * px / 2
        oy = 34
        d.add(f'<g class="bob" style="animation-delay:-{i}s">')
        for r, row in enumerate(TROPHY):
            for k, ch in enumerate(row):
                if ch == "X":
                    d.add(f'<rect x="{ox + k * px}" y="{oy + r * px}" width="{px}" height="{px}" fill="{c[color]}"/>')
        d.add(f'<rect x="{ox + 4 * px}" y="{oy + 2 * px}" width="{px}" height="{px * 2}" fill="{c["bg"]}" opacity=".35"/></g>')
        cx = i * cw + cw / 2
        d.text(cx, 146, title, face="MonoBold", size=13, fill=c[color], anchor="middle", ls=1)
        d.text(cx, 174, event, face="TextBold", size=16, fill=c["line"], anchor="middle")
        if note1:
            d.text(cx, 198, note1, face="Text", size=13.5, fill=c["dim"], anchor="middle")
            d.text(cx, 218, note2, face="Text", size=13.5, fill=c["dim"], anchor="middle")
    d.text(w / 2, 252, "UNITY · C# · NATIONAL GAME JAMS IN PAKISTAN", face="Mono", size=10, fill=c["dim"], anchor="middle", ls=1)


# Buttons, chips and footer -----------------------------------------------------------------------

def button(label: str, width: int):
    def draw(d: Doc, c: dict) -> None:
        h = 44
        d.w, d.h = width, h
        d.add(f'<rect x="1" y="1" width="{width - 2}" height="{h - 2}" rx="10" fill="{c["red"]}"/>')
        d.text(20, 28, label, face="TextBold", size=15, fill=c["on_red"])
        d.add(f'<path d="M{width - 34} 22 H{width - 18} M{width - 24} 16 L{width - 18} 22 L{width - 24} 28" fill="none" stroke="{c["on_red"]}" stroke-width="2" stroke-linecap="round"/>')

    return draw


def chip(label: str, detail: str, width: int):
    def draw(d: Doc, c: dict) -> None:
        h = 52
        d.add(f'<rect x="1" y="1" width="{width - 2}" height="{h - 2}" rx="10" fill="{c["bg"]}" stroke="{c["line"]}" stroke-opacity=".6"/>')
        d.text(16, 22, label.upper(), face="MonoBold", size=10, fill=c["dim"], ls=1)
        d.text(16, 40, detail, face="TextBold", size=14, fill=c["line"])

    return draw


def footer(d: Doc, c: dict) -> None:
    w, h = W, 120
    sheet(d, c, w, h)
    d.text(44, 58, "Drawn in Islamabad, under the Margalla Hills.", face="Text", size=18, fill=c["line"])
    d.text(44, 86, "33.6844 N, 73.0479 E   ·   END OF SHEET A-01", face="Mono", size=11, fill=c["dim"], ls=0.6)
    d.text(w - 44, 72, "masabfarooque.com", face="Hand", size=30, fill=c["red"], anchor="end")


def main() -> None:
    OUT.mkdir(exist_ok=True)
    for old in OUT.glob("*.svg"):
        old.unlink()
    build("header", W, 470, header)
    build("ledger", W, 118, ledger)
    for key in SECTIONS:
        build(f"sec-{key}", W, 96, section(key))
    build("urltoreel", W, 520, urltoreel)
    build("firstdeal", W, 380, firstdeal)
    build("hice", 500, 420, lambda d, c: small_card(
        d, c, "B-02", "MULTI-TENANT SAAS", "Hice.AI",
        ["Staff, hours and reports, run by typing", "plain sentences."], "NEXT.JS · FASTAPI · LANGCHAIN · SUPABASE", hice_visual))
    build("janua", 500, 420, lambda d, c: small_card(
        d, c, "B-03", "FINANCE · EUROPE", "JANUA Financial",
        ["Upload statements, get 50+ ratios, an", "Altman Z-score and a PDF report."], "NEXT.JS · FASTAPI · OCR · POSTGRESQL",
        shot_visual("janua.jpg", "janua-financial-analysis.vercel.app")))
    build("javea", 500, 420, lambda d, c: small_card(
        d, c, "B-04", "BOOKINGS · SPAIN", "Jávea Dénia Rentals",
        ["Scooter and e-bike rentals on the Costa", "Blanca, in Spanish and English."], "NEXT.JS · EXPRESS · MONGODB · STRIPE",
        shot_visual("javea.jpg", "javea-denia-rentals.com")))
    build("validator", 500, 420, lambda d, c: small_card(
        d, c, "B-05", "INTERNAL TOOL · VERSEONE", "Metadata Validator",
        ["Catches the mistakes that get music", "releases rejected by Apple Music."], "REACT · TYPESCRIPT", validator_visual))
    build("nda", W, 76, nda)
    build("toolbox", W, 40 + len(TOOLBOX) * 62 + 16, toolbox)
    build("incident", W, 300, incident)
    build("trophies", W, 270, trophies)
    build("btn-email", 250, 44, button("Start this email", 250))
    build("btn-wall", 210, 44, button("Sign the wall", 210))
    for key, label, detail in [
        ("email", "Email", "masabfarooque1122@gmail.com"),
        ("portfolio", "Portfolio", "masabfarooque.com"),
        ("urltoreel", "Product", "urltoreel.com"),
        ("linkedin", "LinkedIn", "in/masabfarooque"),
        ("fiverr", "Fiverr", "Level 2, 5.0"),
        ("upwork", "Upwork", "Available"),
    ]:
        width = 40 + max(len(detail) * 8, len(label) * 9)
        build(f"chip-{key}", width, 52, chip(label, detail, width))
    build("footer", W, 120, footer)


if __name__ == "__main__":
    main()
