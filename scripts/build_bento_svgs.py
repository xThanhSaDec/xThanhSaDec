"""Build the Obsidian & Amber Bento Lab SVGs for xThanhSaDec's GitHub profile README.

Edit the CONTENT section, then run from the repo root:

    python scripts/build_bento_svgs.py

Output goes to assets/bento/, and README alt text is kept in sync.
Pushing changes to this file also triggers .github/workflows/build-svgs.yml on GitHub.
Fonts (Space Grotesk and IBM Plex Mono, both OFL) are embedded as base64 data URIs and
measured with fontTools for exact wrapping and zero overlaps.
"""

import base64
import re
from html import escape
from pathlib import Path

from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "bento"
FONTS = Path(__file__).resolve().parent / "fonts"

# ── Palette (Obsidian & Amber Bento Lab) ─────────────────────────────────────
BG = "#0A0A0C"
PANEL = "#111115"
INSET = "#17171D"
BORDER = "#26262F"
BORDER_HI = "#3A3A47"
BORDER_WARM = "#4A3615"

TEXT = "#FAFAF9"
SOFT = "#D6D3D1"
MUTED = "#8E8E9B"

AMBER = "#F59E0B"
GOLD = "#FBBF24"
CORAL = "#FB7185"
SAGE = "#4ADE80"
INK = "#0B0B0E"

W = 880

# ── CONTENT ──────────────────────────────────────────────────────────────────
NAME = "Tran Huynh Xuan Thanh"
EYEBROW = "ARTIFICIAL INTELLIGENCE UNDERGRADUATE"
PITCH = (
    "Turning computer vision, Vietnamese RAG, and explainable ML research "
    "into reliable, deployed full-stack systems."
)
TOP_STATUS = "AVAILABLE FOR AI / ML & DATA SCIENCE INTERNSHIPS"
TOP_META = "HCMUTE · HO CHI MINH CITY · 2023—2027"
FOCUS_TAGS = ["01 / COMPUTER VISION", "02 / RAG & LLMS", "03 / FAIR ML"]

TELEMETRY = [
    ("EUREKA '25", "SEMI-FINALIST", AMBER),
    ("FAIR ML AUC", "0.928", TEXT),
    ("NUTRIDISH", "131 CLASSES", TEXT),
]

LINK_TILES = [
    ("linkedin", "01 // LINKEDIN", "Connect", True),
    ("portfolio", "02 // PORTFOLIO", "Live Site", False),
    ("credly", "03 // CREDLY", "AWS Badges", False),
    ("resume", "04 // RESUME", "Open PDF", False),
]

STACK_MATRIX = [
    ("AI & ML", ["PyTorch", "TensorFlow", "LangChain", "FAISS", "LightGBM", "SHAP"]),
    ("BACKEND", ["Python", "Flask", "Node.js", "Express", "PostgreSQL", "Supabase"]),
    ("WEB & OPS", ["React", "TypeScript", "AWS", "Docker", "Socket.IO", "PowerBI"]),
]

LEDGER = [
    ("GPA", "3.32 / 4.00", "B.IT — AI Major", AMBER),
    ("RESEARCH", "Eureka 2025", "Semi-finalist", TEXT),
    ("ENGLISH", "IELTS 6.0", "Academic", TEXT),
    ("CERTS", "AWS · Scrum", "Credly & Axon Active", GOLD),
]

SECTIONS = [
    ("work", "01", "SELECTED SYSTEMS & RESEARCH", "4 FEATURED BUILDS"),
    ("activity", "02", "GITHUB TELEMETRY", "SYNCED EVERY 12H"),
]

SECTION_THEMES = {
    "dark": {"title": TEXT, "meta": MUTED, "line": "#26262F", "badge_bg": "#1B1610", "badge_bd": "#4A3615", "badge_tx": AMBER},
    "light": {"title": "#111115", "meta": "#52525B", "line": "#D4D4D8", "badge_bg": "#FEF3C7", "badge_bd": "#F59E0B", "badge_tx": "#92400E"},
}

FOOTER_LEFT = "XTHANHSADEC // AI & DATA SCIENCE"
FOOTER_RIGHT = "HO CHI MINH CITY · OPEN TO INTERNSHIPS"


# ── Fonts and measurement ────────────────────────────────────────────────────
def _b64(path: Path) -> str:
    return base64.b64encode(path.read_bytes()).decode()


FACES = {
    ("s", w): (
        f"@font-face{{font-family:'SpaceGrotesk';font-weight:{w};"
        f"src:url(data:font/woff;base64,{_b64(FONTS / f'space-grotesk-{w}.woff')}) format('woff')}}"
    )
    for w in (400, 500, 600, 700)
}
FACES[("m", 400)] = (
    "@font-face{font-family:'PlexMono';font-weight:400;"
    f"src:url(data:font/woff2;base64,{_b64(FONTS / 'plex-mono-400.woff2')}) format('woff2')}}"
)


class Grotesk:
    def __init__(self, weight: int):
        font = TTFont(FONTS / f"space-grotesk-{weight}.woff")
        self.cmap = font.getBestCmap()
        self.hmtx = font["hmtx"]
        self.upm = font["head"].unitsPerEm

    def width(self, s: str, size: float) -> float:
        missing = sorted({c for c in s if ord(c) not in self.cmap})
        if missing:
            raise SystemExit(f"Space Grotesk {missing} missing in {s!r}")
        return sum(self.hmtx[self.cmap[ord(c)]][0] for c in s) * size / self.upm


METRICS = {w: Grotesk(w) for w in (400, 500, 600, 700)}
_used: set[tuple[str, int]] = set()


def measure(s: str, size: float, weight: int = 400, family: str = "s", ls: float = 0.0) -> float:
    base = len(s) * 0.6 * size if family == "m" else METRICS[weight].width(s, size)
    return base + ls * max(len(s) - 1, 0)


def wrap(text: str, size: float, width: float, weight: int = 400) -> list[str]:
    lines, line = [], ""
    for word in text.split():
        trial = f"{line} {word}".strip()
        if line and measure(trial, size, weight) > width:
            lines.append(line)
            line = word
        else:
            line = trial
    return lines + [line]


def t(
    x: float,
    y: float,
    s: str,
    size: float,
    fill: str = TEXT,
    weight: int = 400,
    family: str = "s",
    anchor: str = "start",
    ls: float = 0.0,
) -> str:
    _used.add((family, 400 if family == "m" else weight))
    a = f' text-anchor="{anchor}"' if anchor != "start" else ""
    sp = f' letter-spacing="{ls}"' if ls else ""
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" class="{family}" font-size="{size}" '
        f'font-weight="{weight}" fill="{fill}"{a}{sp}>{escape(s)}</text>'
    )


BASE_CSS = (
    ".s{font-family:'SpaceGrotesk',system-ui,sans-serif}"
    ".m{font-family:'PlexMono',ui-monospace,monospace}"
    "@keyframes pulse{0%{transform:scale(1);opacity:.8}100%{transform:scale(2.8);opacity:0}}"
    ".pu{transform-box:fill-box;transform-origin:center;animation:pulse 2s ease-out infinite}"
    "@keyframes blink{0%,100%{opacity:.35}50%{opacity:1}}"
    ".bl{animation:blink 2.4s ease-in-out infinite}"
    "@keyframes flow{0%{stroke-dashoffset:24}100%{stroke-dashoffset:0}}"
    ".flw{animation:flow 1.8s linear infinite}"
    "@keyframes sweep{0%,100%{opacity:.55}50%{opacity:1}}"
    ".sw{animation:sweep 3s ease-in-out infinite}"
)


def svg(w: float, h: float, body: str, title: str) -> str:
    faces = "".join(FACES[k] for k in sorted(_used))
    _used.clear()
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img"><title>{escape(title)}</title>'
        f"<style>{faces}{BASE_CSS}</style>{body}</svg>"
    )


def arrow_ne(x: float, y: float, color: str) -> str:
    """Crisp 9x9 northeast arrow vector."""
    return (
        f'<path d="M{x} {y + 8}L{x + 8} {y}M{x + 2} {y}H{x + 8}V{y + 6}" '
        f'fill="none" stroke="{color}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>'
    )


def dot_pattern(pid: str) -> str:
    return (
        f'<pattern id="{pid}" width="20" height="20" patternUnits="userSpaceOnUse">'
        f'<circle cx="1.5" cy="1.5" r="1" fill="#2A2A36" opacity=".65"/>'
        f"</pattern>"
    )


# ── 1. Split Editorial Hero Bento ────────────────────────────────────────────
def build_hero() -> str:
    H = 312
    name_size = 42
    while measure(NAME, name_size, 700, ls=-1.1) > 492 and name_size > 32:
        name_size -= 1
    pitch_lines = wrap(PITCH, 15.5, 485)

    # Bottom focus chips on left column
    chips = []
    cx = 32.0
    for tag in FOCUS_TAGS:
        cw = measure(tag, 10.5, family="m") + 20
        chips.append(
            f'<rect x="{cx:.1f}" y="254" width="{cw:.1f}" height="26" rx="6" '
            f'fill="{INSET}" stroke="{BORDER}"/>'
            + t(cx + cw / 2, 270.5, tag, 10.5, SOFT, family="m", anchor="middle")
        )
        cx += cw + 8

    # Right column: Live Experiment Monitor Card (x=548..848, w=300, y=68..282, h=214)
    rx, ry, rw, rh = 548, 68, 300, 214
    mon = [
        f'<rect x="{rx}" y="{ry}" width="{rw}" height="{rh}" rx="12" fill="{INSET}" stroke="{BORDER_HI}"/>',
        f'<path d="M{rx} {ry + 34}H{rx + rw}" stroke="{BORDER}"/>',
        f'<circle cx="{rx + 16}" cy="{ry + 17}" r="3.5" fill="{AMBER}" class="bl"/>',
        t(rx + 28, ry + 21, "EXPERIMENTS.LOG", 10.5, SOFT, family="m"),
        f'<rect x="{rx + rw - 54}" y="{ry + 9}" width="42" height="16" rx="4" fill="#261D0D" stroke="{BORDER_WARM}"/>',
        t(rx + rw - 33, ry + 20.5, "LIVE", 9.5, AMBER, family="m", anchor="middle"),
        # Mini sparkline grid & smooth ascending AUC/accuracy curve
        f'<path d="M{rx + 18} {ry + 54}H{rx + rw - 18}M{rx + 18} {ry + 78}H{rx + rw - 18}'
        f'M{rx + 18} {ry + 102}H{rx + rw - 18}" stroke="#23232E" stroke-dasharray="2 3"/>',
        f'<path d="M{rx + 18} {ry + 100} C{rx + 64} {ry + 96}, {rx + 96} {ry + 74}, '
        f'{rx + 148} {ry + 68} S{rx + 224} {ry + 54}, {rx + rw - 24} {ry + 48} '
        f'V{ry + 106} H{rx + 18} Z" fill="url(#spark-fill)"/>',
        f'<path d="M{rx + 18} {ry + 100} C{rx + 64} {ry + 96}, {rx + 96} {ry + 74}, '
        f'{rx + 148} {ry + 68} S{rx + 224} {ry + 54}, {rx + rw - 24} {ry + 48}" '
        f'fill="none" stroke="{AMBER}" stroke-width="2.2" stroke-linecap="round"/>',
        f'<circle cx="{rx + rw - 24}" cy="{ry + 48}" r="4" fill="{GOLD}" class="pu"/>',
        f'<circle cx="{rx + rw - 24}" cy="{ry + 48}" r="3.5" fill="{GOLD}"/>',
        f'<path d="M{rx + 16} {ry + 120}H{rx + rw - 16}" stroke="{BORDER}"/>',
    ]
    for k, (label, val, col) in enumerate(TELEMETRY):
        row_y = ry + 142 + k * 27
        mon.append(t(rx + 18, row_y, label, 10.5, MUTED, family="m"))
        mon.append(t(rx + rw - 18, row_y, val, 11.5, col, family="m", anchor="end"))

    body = [
        "<defs>"
        f'<clipPath id="hc"><rect width="{W}" height="{H}" rx="16"/></clipPath>'
        + dot_pattern("hdots")
        + '<radialGradient id="hglow" cx="84%" cy="10%" r="55%">'
        f'<stop offset="0%" stop-color="{AMBER}" stop-opacity=".16"/>'
        f'<stop offset="55%" stop-color="{CORAL}" stop-opacity=".05"/>'
        f'<stop offset="100%" stop-color="{PANEL}" stop-opacity="0"/>'
        "</radialGradient>"
        '<linearGradient id="spark-fill" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{AMBER}" stop-opacity=".28"/>'
        f'<stop offset="100%" stop-color="{AMBER}" stop-opacity="0"/>'
        "</linearGradient>"
        "</defs>",
        '<g clip-path="url(#hc)">',
        f'<rect width="{W}" height="{H}" fill="{PANEL}"/>',
        f'<rect width="{W}" height="{H}" fill="url(#hdots)"/>',
        f'<rect width="{W}" height="{H}" fill="url(#hglow)"/>',
        # Top status micro-bar
        f'<rect width="{W}" height="46" fill="{BG}" fill-opacity=".65"/>',
        f'<path d="M0 46H{W}" stroke="{BORDER}"/>',
        f'<circle cx="28" cy="23" r="4" fill="{SAGE}" class="pu"/>',
        f'<circle cx="28" cy="23" r="4" fill="{SAGE}"/>',
        t(42, 27, TOP_STATUS, 10.5, SOFT, family="m", ls=0.4),
        t(W - 26, 27, TOP_META, 10.5, MUTED, family="m", anchor="end"),
        # Left editorial column
        t(32, 92, EYEBROW, 11, AMBER, family="m", ls=0.8),
        t(32, 146, NAME, name_size, TEXT, 700, ls=-1.1),
        "".join(t(32, 184 + 25 * k, line, 15.5, SOFT, 400) for k, line in enumerate(pitch_lines)),
        "".join(chips),
        # Right live telemetry panel
        "".join(mon),
        f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="15.5" fill="none" stroke="{BORDER}"/>',
        "</g>",
    ]
    return svg(W, H, "".join(body), f"{NAME} — {EYEBROW}. {PITCH}")


# ── 2. Bento Link Tiles (4-across rectangular tiles) ─────────────────────────
def build_tile(kicker: str, label: str, primary: bool) -> str:
    tw, th = 212, 68
    if primary:
        bg, bd, kcol, lcol, acol = AMBER, GOLD, "#422006", INK, INK
    else:
        bg, bd, kcol, lcol, acol = PANEL, BORDER, MUTED, TEXT, AMBER
    body = (
        f'<rect x=".5" y=".5" width="{tw - 1}" height="{th - 1}" rx="12" fill="{bg}" stroke="{bd}"/>'
        + t(18, 25, kicker, 9.5, kcol, family="m", ls=0.4)
        + t(18, 50, label, 16, lcol, 700)
        + arrow_ne(tw - 28, 39, acol)
    )
    return svg(tw, th, body, f"{kicker}: {label}")


# ── 3. Asymmetric 2-Column Overview Bento (Matrix + Ledger) ──────────────────
def build_overview() -> str:
    H = 248
    lw = 532
    rx = lw + 12
    rw = W - rx  # 336

    # Left Cell: Technical Matrix
    left = [
        f'<rect x=".5" y=".5" width="{lw - 1}" height="{H - 1}" rx="14" fill="{PANEL}" stroke="{BORDER}"/>',
        t(24, 34, "// TECHNICAL MATRIX", 11, AMBER, family="m", ls=0.6),
        t(lw - 24, 34, "3 CORE LAYERS", 10, MUTED, family="m", anchor="end"),
        f'<path d="M24 48H{lw - 24}" stroke="{BORDER}"/>',
    ]
    for idx, (cat, items) in enumerate(STACK_MATRIX):
        row_y = 76 + idx * 58
        if idx > 0:
            left.append(f'<path d="M24 {row_y - 22}H{lw - 24}" stroke="#1D1D25"/>')
        left.append(t(24, row_y + 11, cat, 10, MUTED, family="m"))
        px = 96.0
        for item in items:
            pw = measure(item, 11.5, 500) + 14
            if px + pw > lw - 18:
                break
            left.append(
                f'<rect x="{px:.1f}" y="{row_y - 6}" width="{pw:.1f}" height="25" rx="6" '
                f'fill="{INSET}" stroke="{BORDER}"/>'
                + t(px + pw / 2, row_y + 10.5, item, 11.5, SOFT, 500, anchor="middle")
            )
            px += pw + 5

    # Right Cell: Credentials Ledger (NO floating circles!)
    right = [
        f'<rect x="{rx + 0.5}" y=".5" width="{rw - 1}" height="{H - 1}" rx="14" fill="{PANEL}" stroke="{BORDER}"/>',
        t(rx + 22, 34, "// CREDENTIALS LEDGER", 11, AMBER, family="m", ls=0.6),
        f'<path d="M{rx + 22} 48H{rx + rw - 22}" stroke="{BORDER}"/>',
    ]
    for idx, (key, val, sub, col) in enumerate(LEDGER):
        ry = 78 + idx * 44
        if idx > 0:
            right.append(f'<path d="M{rx + 22} {ry - 24}H{rx + rw - 22}" stroke="#1D1D25"/>')
        right.append(t(rx + 22, ry, key, 10, MUTED, family="m"))
        right.append(t(rx + 22, ry + 15, sub, 11.5, MUTED, 400))
        right.append(t(rx + rw - 22, ry + 8, val, 16, col, 700, anchor="end"))

    return svg(W, H, "".join(left + right), overview_alt())


# ── 4. Editorial Section Divider (Dark & Light) ──────────────────────────────
def build_section(num: str, title: str, meta: str, theme: str) -> str:
    H = 44
    pal = SECTION_THEMES[theme]
    tw = measure(title, 15.5, 700, ls=0.5)
    mw = measure(meta, 10.5, family="m")
    l_start = 46 + tw + 16
    l_end = W - 6 - mw - 16
    body = (
        f'<rect x="2" y="10" width="30" height="24" rx="6" fill="{pal["badge_bg"]}" stroke="{pal["badge_bd"]}"/>'
        + t(17, 26, num, 11, pal["badge_tx"], family="m", anchor="middle")
        + t(46, 27, title, 15.5, pal["title"], 700, ls=0.5)
        + f'<path d="M{l_start:.1f} 22H{l_end:.1f}" stroke="{pal["line"]}" stroke-width="1"/>'
        + t(W - 6, 26, meta, 10.5, pal["meta"], family="m", anchor="end")
    )
    return svg(W, H, body, f"{num} {title} — {meta}")


# ── 5. Flagship Full-Width Horizontal Cards ──────────────────────────────────
def _spec_pills(x0: float, y: float, items: list[str]) -> str:
    out, x = [], x0
    for item in items:
        pw = measure(item, 11, family="m") + 18
        out.append(
            f'<rect x="{x:.1f}" y="{y}" width="{pw:.1f}" height="24" rx="6" '
            f'fill="{INSET}" stroke="{BORDER}"/>'
            + t(x + pw / 2, y + 15.5, item, 11, SOFT, family="m", anchor="middle")
        )
        x += pw + 8
    return "".join(out)


def build_nutridish() -> str:
    H = 212
    desc = wrap(
        "AI food recognition platform classifying 131 international & Vietnamese dishes "
        "from photos using ResNet-50 and Vision Transformer, tracking daily macros on Supabase.",
        14,
        482,
    )
    # Right inset panel: Factual Vision System Specs (x=548..856, w=308, y=26..186, h=160)
    rx, ry, rw, rh = 548, 26, 308, 160
    bars = [
        ("FOOD-101 + VN30", "131 CLASSES", 0.94, AMBER),
        ("BACKBONES", "RESNET-50 + VIT", 0.88, GOLD),
        ("FLASK REST API", "12 ENDPOINTS", 0.80, CORAL),
    ]
    bar_svg = []
    for k, (lbl, val, pct, col) in enumerate(bars):
        by = ry + 58 + k * 34
        bar_svg += [
            t(rx + 18, by, lbl, 10, SOFT, family="m"),
            t(rx + rw - 18, by, val, 10, col, family="m", anchor="end"),
            f'<rect x="{rx + 18}" y="{by + 7}" width="{rw - 36}" height="6" rx="3" fill="#23232E"/>',
            f'<rect x="{rx + 18}" y="{by + 7}" width="{(rw - 36) * pct:.1f}" height="6" rx="3" fill="{col}" class="sw"/>',
        ]
    panel = [
        f'<rect x="{rx}" y="{ry}" width="{rw}" height="{rh}" rx="10" fill="{INSET}" stroke="{BORDER_HI}"/>',
        f'<path d="M{rx} {ry + 32}H{rx + rw}" stroke="{BORDER}"/>',
        f'<circle cx="{rx + 16}" cy="{ry + 16}" r="3.5" fill="{AMBER}"/>',
        t(rx + 28, ry + 20, "VISION PIPELINE // PYTORCH", 10, MUTED, family="m"),
        "".join(bar_svg),
    ]

    body = [
        f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="14" fill="{PANEL}" stroke="{BORDER_WARM}"/>',
        f'<rect x="1" y="24" width="3" height="{H - 48}" rx="1.5" fill="{AMBER}"/>',
        t(32, 38, "01 · COMPUTER VISION · PYTORCH · FLASK", 10.5, AMBER, family="m", ls=0.5),
        t(32, 72, "NutriDish — AI Nutrition Tracker", 23, TEXT, 700, ls=-0.4),
        "".join(t(32, 100 + 21 * k, line, 14, MUTED) for k, line in enumerate(desc)),
        _spec_pills(32, 166, ["131 Dishes", "ResNet-50 + ViT", "Supabase · Docker"]),
        "".join(panel),
    ]
    return svg(W, H, "".join(body), "NutriDish: AI food recognition across 131 dishes with ResNet-50 and Vision Transformer.")


def build_medprecision() -> str:
    H = 212
    desc = wrap(
        "Full-stack hospital booking system with an AI symptom checker, Vietnamese RAG "
        "chatbot (LangChain, FAISS, Qwen LLM), QR payment, and real-time Socket.IO alerts.",
        14,
        482,
    )
    # Right inset panel: Animated RAG Pipeline Flowchart
    rx, ry, rw, rh = 548, 26, 308, 160
    panel = [
        f'<rect x="{rx}" y="{ry}" width="{rw}" height="{rh}" rx="10" fill="{INSET}" stroke="{BORDER_HI}"/>',
        f'<path d="M{rx} {ry + 32}H{rx + rw}" stroke="{BORDER}"/>',
        f'<circle cx="{rx + 16}" cy="{ry + 16}" r="3.5" fill="{CORAL}"/>',
        t(rx + 28, ry + 20, "RAG PIPELINE // LANGCHAIN", 10, MUTED, family="m"),
        # Node 1
        f'<rect x="{rx + 16}" y="{ry + 50}" width="80" height="44" rx="8" fill="{PANEL}" stroke="{BORDER_HI}"/>',
        t(rx + 56, ry + 69, "SYMPTOM", 9.5, MUTED, family="m", anchor="middle"),
        t(rx + 56, ry + 84, "Query", 12, TEXT, 600, anchor="middle"),
        # Connector 1->2
        f'<path d="M{rx + 96} {ry + 72}H{rx + 114}" stroke="{AMBER}" stroke-width="1.6" stroke-dasharray="4 3" class="flw"/>',
        # Node 2 (Highlighted RAG core)
        f'<rect x="{rx + 114}" y="{ry + 50}" width="84" height="44" rx="8" fill="#221A0E" stroke="{AMBER}"/>',
        t(rx + 156, ry + 69, "FAISS + LLM", 9.5, AMBER, family="m", anchor="middle"),
        t(rx + 156, ry + 84, "Qwen RAG", 12, GOLD, 700, anchor="middle"),
        # Connector 2->3
        f'<path d="M{rx + 198} {ry + 72}H{rx + 216}" stroke="{AMBER}" stroke-width="1.6" stroke-dasharray="4 3" class="flw"/>',
        # Node 3
        f'<rect x="{rx + 216}" y="{ry + 50}" width="76" height="44" rx="8" fill="{PANEL}" stroke="{BORDER_HI}"/>',
        t(rx + 254, ry + 69, "ACTION", 9.5, MUTED, family="m", anchor="middle"),
        t(rx + 254, ry + 84, "QR Book", 12, TEXT, 600, anchor="middle"),
        # Bottom live status bar inside diagram
        f'<rect x="{rx + 16}" y="{ry + 112}" width="{rw - 32}" height="30" rx="7" fill="{PANEL}" stroke="{BORDER}"/>',
        f'<circle cx="{rx + 30}" cy="{ry + 127}" r="3.5" fill="{SAGE}" class="pu"/>',
        f'<circle cx="{rx + 30}" cy="{ry + 127}" r="3.5" fill="{SAGE}"/>',
        t(rx + 42, ry + 131, "SAFETY FALLBACK · REALTIME SOCKET.IO", 9.5, SOFT, family="m"),
    ]

    body = [
        f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="14" fill="{PANEL}" stroke="{BORDER}"/>',
        f'<rect x="1" y="24" width="3" height="{H - 48}" rx="1.5" fill="{CORAL}"/>',
        t(32, 38, "02 · RAG CHATBOT · HEALTHCARE · FULL-STACK", 10.5, CORAL, family="m", ls=0.5),
        t(32, 72, "MedPrecision — Hospital Booking", 23, TEXT, 700, ls=-0.4),
        "".join(t(32, 100 + 21 * k, line, 14, MUTED) for k, line in enumerate(desc)),
        _spec_pills(32, 166, ["LangChain · FAISS", "Qwen LLM", "React · Node · MySQL"]),
        "".join(panel),
    ]
    return svg(W, H, "".join(body), "MedPrecision: Hospital appointment system with Vietnamese RAG chatbot powered by LangChain, FAISS, and Qwen.")


# ── 6. Compact Paired Bento Duo (Research + Fair ML) ─────────────────────────
def build_retinal() -> str:
    CW, CH = 434, 260
    desc = wrap(
        "Scientific research on high-resolution retinal vessel analysis using Deep Learning "
        "for fine medical image segmentation.",
        13.5,
        CW - 48,
    )
    # Panoramic micro-vessel scan strip (x=24..410, y=148..202)
    vessels = (
        "M36 184 C102 168, 164 196, 236 180 C294 168, 344 190, 398 176"
        "M108 176 C138 168, 168 166, 202 170 M190 188 C226 196, 268 196, 312 188"
        "M266 176 C294 168, 324 166, 360 170 M64 188 C92 194, 122 196, 152 192"
    )
    strip = (
        f'<rect x="24" y="148" width="{CW - 48}" height="54" rx="8" fill="{INSET}" stroke="{BORDER}"/>'
        + t(36, 163, "ROI // HIGH-RES FUNDUS VESSEL MAP", 9, MUTED, family="m")
        + f'<path d="{vessels}" fill="none" stroke="{AMBER}" stroke-width="1.5" stroke-opacity=".85" stroke-linecap="round"/>'
        f'<rect x="196" y="168" width="52" height="28" rx="4" fill="none" stroke="{CORAL}" stroke-dasharray="3 2"/>'
        f'<circle cx="222" cy="182" r="3" fill="{CORAL}" class="pu"/>'
    )
    body = [
        f'<rect x=".5" y=".5" width="{CW - 1}" height="{CH - 1}" rx="14" fill="{PANEL}" stroke="{BORDER}"/>',
        t(24, 34, "03 · EUREKA 2025 SEMI-FINALIST", 10.5, AMBER, family="m", ls=0.4),
        arrow_ne(CW - 32, 24, MUTED),
        t(24, 64, "Retinal Vessel Segmentation", 20, TEXT, 700, ls=-0.3),
        "".join(t(24, 90 + 20 * k, line, 13.5, MUTED) for k, line in enumerate(desc)),
        strip,
        f'<path d="M24 216H{CW - 24}" stroke="#1E1E27"/>',
        t(24, 240, "Eureka '25 Semi-finalist", 12, GOLD, 600),
        t(CW - 24, 240, "10/2024 — 07/2025", 10.5, MUTED, family="m", anchor="end"),
    ]
    return svg(CW, CH, "".join(body), "Retinal Vessel Segmentation: Eureka Scientific Research Competition 2025 Semi-finalist.")


def build_fairml() -> str:
    CW, CH = 434, 260
    desc = wrap(
        "Imbalanced 1994 US Census income modeling with LightGBM + SMOTE, audited via "
        "SHAP explainability and demographic fairness checks.",
        13.5,
        CW - 48,
    )
    # Compact benchmark bar box (x=24..410, y=148..202)
    bw = CW - 76
    bench = (
        f'<rect x="24" y="148" width="{CW - 48}" height="54" rx="8" fill="{INSET}" stroke="{BORDER}"/>'
        + t(38, 165, "ROC-AUC (LIGHTGBM + SMOTE)", 9.5, SOFT, family="m")
        + t(CW - 38, 165, "0.928", 10.5, AMBER, family="m", anchor="end")
        + f'<rect x="38" y="170" width="{bw}" height="4.5" rx="2" fill="#252530"/>'
        + f'<rect x="38" y="170" width="{bw * 0.928:.1f}" height="4.5" rx="2" fill="{AMBER}"/>'
        + t(38, 189, "F1-SCORE (MINORITY CLASS)", 9.5, SOFT, family="m")
        + t(CW - 38, 189, "0.726", 10.5, CORAL, family="m", anchor="end")
        + f'<rect x="38" y="194" width="{bw}" height="4" rx="2" fill="#252530"/>'
        + f'<rect x="38" y="194" width="{bw * 0.726:.1f}" height="4" rx="2" fill="{CORAL}"/>'
    )
    body = [
        f'<rect x=".5" y=".5" width="{CW - 1}" height="{CH - 1}" rx="14" fill="{PANEL}" stroke="{BORDER}"/>',
        t(24, 34, "04 · EXPLAINABLE AI & FAIRNESS", 10.5, CORAL, family="m", ls=0.4),
        arrow_ne(CW - 32, 24, MUTED),
        t(24, 64, "Fair ML Income Analysis", 20, TEXT, 700, ls=-0.3),
        "".join(t(24, 90 + 20 * k, line, 13.5, MUTED) for k, line in enumerate(desc)),
        bench,
        f'<path d="M24 216H{CW - 24}" stroke="#1E1E27"/>',
        t(24, 240, "LightGBM · SMOTE · SHAP", 12, TEXT, 600),
        t(CW - 24, 240, "INDS_FINAL_", 10.5, MUTED, family="m", anchor="end"),
    ]
    return svg(CW, CH, "".join(body), "Fair ML Income Analysis: LightGBM + SMOTE achieving 0.928 ROC-AUC and 0.726 F1 with SHAP bias auditing.")


# ── 7. Minimal Colophon Footer ───────────────────────────────────────────────
def build_footer() -> str:
    H = 56
    dot_x = W - 26 - measure(FOOTER_RIGHT, 10.5, family="m") - 12
    body = (
        f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="12" fill="{PANEL}" stroke="{BORDER}"/>'
        + t(24, 32.5, FOOTER_LEFT, 10.5, MUTED, family="m", ls=0.6)
        + f'<circle cx="{dot_x:.1f}" cy="28" r="3.5" fill="{AMBER}" class="bl"/>'
        + t(W - 26, 32.5, FOOTER_RIGHT, 10.5, AMBER, family="m", anchor="end")
    )
    return svg(W, H, body, f"{FOOTER_LEFT} — {FOOTER_RIGHT}")


def overview_alt() -> str:
    flat_stack = ", ".join(item for _, items in STACK_MATRIX for item in items)
    facts = ", ".join(f"{k}: {v} ({s})" for k, v, s, _ in LEDGER)
    return f"Technical Matrix ({flat_stack}) and Credentials Ledger ({facts})."


def sync_readme_alt() -> None:
    readme = ROOT / "README.md"
    if not readme.exists():
        return
    text = readme.read_text(encoding="utf-8")
    alt = escape(overview_alt(), quote=True)
    new, n = re.subn(
        r'(src="\./assets/bento/bento-overview\.svg"[^>]*?alt=")[^"]*(")',
        lambda m: m.group(1) + alt + m.group(2),
        text,
    )
    if n == 1 and new != text:
        readme.write_text(new, encoding="utf-8")
        print("updated README.md alt text")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    files = {
        "hero-bento.svg": build_hero(),
        "bento-overview.svg": build_overview(),
        "work-nutridish.svg": build_nutridish(),
        "work-medprecision.svg": build_medprecision(),
        "work-retinal.svg": build_retinal(),
        "work-fairml.svg": build_fairml(),
        "footer-bento.svg": build_footer(),
        **{
            f"sec-{slug}-{theme}.svg": build_section(num, title, meta, theme)
            for slug, num, title, meta in SECTIONS
            for theme in SECTION_THEMES
        },
    }
    for slug, kicker, label, primary in LINK_TILES:
        files[f"tile-{slug}.svg"] = build_tile(kicker, label, primary)

    for name, content in files.items():
        (OUT / name).write_text(content, encoding="utf-8")
        print(f"wrote assets/bento/{name} ({len(content) // 1024} KB)")
    sync_readme_alt()


if __name__ == "__main__":
    main()
