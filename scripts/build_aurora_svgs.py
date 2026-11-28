"""Build the Aurora Night SVGs used by xThanhSaDec's GitHub profile README.

Edit the CONTENT section, then run from the repo root:

    python scripts/build_aurora_svgs.py

Output goes to assets/aurora/, and the README alt text for the about panel is kept in sync.
Pushing a change to this file also runs it on GitHub (.github/workflows/build-svgs.yml).
Fonts (Outfit and IBM Plex Mono, both OFL) are embedded into every SVG because GitHub blocks
external resources inside images. Text is measured with fontTools so wrapping and pill widths
follow exact glyph widths.
"""

import base64
import re
from html import escape
from pathlib import Path

from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "aurora"
FONTS = Path(__file__).resolve().parent / "fonts"

# ── Palette (Aurora Night) ───────────────────────────────────────────────────
# Transitions smoothly from deep polar night sky to cosmic nebula & aurora horizon.
VOID = "#070B19"
NEBULA = "#0D152C"
HORIZON = "#101A36"
CARD = "#0E1730"
CARD_LINE = "#1E2E58"
PILL_BG = "#142246"
PILL_LINE = "#284073"

TEXT = "#ECF7FF"
SOFT = "#C4D9EC"
MUTED = "#8AA6C8"

MINT = "#34F5C5"     # primary aurora emerald-mint
CYAN = "#38BDF8"     # aurora ice-cyan
VIOLET = "#A78BFA"   # cosmic nebula violet
ROSE = "#F472B6"     # subtle starlight accent
INK = "#041E1D"      # high-contrast text on bright aurora pills

W = 880
CW = 432

# ── CONTENT ──────────────────────────────────────────────────────────────────
# Outfit ships as its Latin-1 subset: keep strings in standard English / Latin-1.
NAME = "Tran Huynh Xuan Thanh"
TAGLINE = "AI & Data Science student focused on Computer Vision, RAG, and Explainable ML."
SKY_NOTE = "Ho Chi Minh City, Vietnam"
AT_A_GLANCE = [
    ("School", "HCMUTE"),
    ("Major", "AI (2023 - 2027)"),
]
STATUS = "open to internships"

ABOUT = (
    "IT student majoring in Artificial Intelligence at HCMUTE, turning machine learning "
    "research into practical products. Experienced in computer vision, medical image "
    "segmentation, Vietnamese RAG chatbots, and explainable ML pipelines."
)
ORBS = [
    ("3.32", "GPA / 4.00", MINT),
    ("Eureka '25", "Semi-finalist", VIOLET),
    ("6.0", "IELTS · AWS", CYAN),
]
STACK = ["Python", "PyTorch", "LangChain", "Flask", "React", "PostgreSQL", "AWS", "Docker"]

ZONES = {
    "profile": "Profile",
    "about": "About me",
    "projects": "Projects",
    "activity": "GitHub activity",
}

PROJECTS = [
    {
        "slug": "nutridish",
        "art": "nutridish",
        "caption": "Computer Vision · PyTorch · Flask",
        "title": "NutriDish - AI Nutrition Tracker",
        "desc": (
            "Recognizes 131 international and Vietnamese dishes from photos using ResNet-50 "
            "& Vision Transformer, with daily macro tracking on Supabase."
        ),
        "metrics": [("131", "food classes"), ("ViT + ResNet", "PyTorch models")],
    },
    {
        "slug": "medprecision",
        "art": "chat",
        "caption": "RAG Chatbot · Full-Stack · Healthcare",
        "title": "MedPrecision Appointment",
        "desc": (
            "Hospital booking platform featuring an AI symptom checker, Vietnamese RAG "
            "chatbot (LangChain, FAISS, Qwen), QR payment, and real-time alerts."
        ),
        "metrics": [("FAISS + Qwen", "RAG assistant"), ("Socket.IO", "real-time booking")],
        "chat": [
            ("fever & sore throat", "Internal Med"),
            ("book 9:00 AM slot", "Confirmed"),
        ],
    },
    {
        "slug": "retinal",
        "art": "fundus",
        "caption": "Eureka Semi-finalist 2025 · Research",
        "title": "Retinal Vessel Segmentation",
        "desc": (
            "Scientific research on advanced retinal vessel analysis using Deep Learning "
            "for high-resolution medical image segmentation (10/2024 - 07/2025)."
        ),
        "metrics": [("Eureka '25", "Semi-finalist"), ("High-Res", "DL segmentation")],
    },
    {
        "slug": "fairml",
        "art": "fairml",
        "caption": "Explainable AI · Fairness · Tabular ML",
        "title": "Fair ML Income Analysis",
        "desc": (
            "Income classification on imbalanced 1994 US Census data with LightGBM + SMOTE, "
            "audited using SHAP explainability and demographic bias analysis."
        ),
        "metrics": [("0.928", "ROC-AUC"), ("0.726", "F1 (LightGBM)")],
    },
]

BUTTONS = [
    ("linkedin", "LinkedIn", True),
    ("portfolio", "Portfolio", False),
    ("credly", "Credly", False),
    ("resume", "Resume", False),
]

HEADINGS = [
    ("projects", "projects", "Selected projects & research"),
    ("activity", "activity", "Updated every 12 hours"),
]

HEADING_THEMES = {
    "dark": {"label": MINT, "title": TEXT, "meta": MUTED, "line": "#1E2E58"},
    "light": {"label": "#0D7A67", "title": "#0F172A", "meta": "#475569", "line": "#CBD5E1"},
}

FOOTER = "Thanks for visiting · Open to AI & Data Science Internships"


# ── Fonts and text measurement ───────────────────────────────────────────────
def _b64(path: Path) -> str:
    return base64.b64encode(path.read_bytes()).decode()


FACES = {
    ("o", w): (
        f"@font-face{{font-family:'Outfit';font-weight:{w};"
        f"src:url(data:font/woff;base64,{_b64(FONTS / f'outfit-{w}.woff')}) format('woff')}}"
    )
    for w in (400, 600, 700)
}
FACES[("p", 400)] = (
    "@font-face{font-family:'Plex';font-weight:400;"
    f"src:url(data:font/woff2;base64,{_b64(FONTS / 'plex-mono-400.woff2')}) format('woff2')}}"
)


class Outfit:
    """Advance widths for one Outfit weight, used to wrap and size text accurately."""

    def __init__(self, weight: int):
        font = TTFont(FONTS / f"outfit-{weight}.woff")
        self.cmap = font.getBestCmap()
        self.hmtx = font["hmtx"]
        self.upm = font["head"].unitsPerEm

    def width(self, s: str, size: float) -> float:
        missing = sorted({c for c in s if ord(c) not in self.cmap})
        if missing:
            raise SystemExit(
                f"Outfit has no glyph for {missing} in {s!r}; keep SVG text within Latin-1."
            )
        return sum(self.hmtx[self.cmap[ord(c)]][0] for c in s) * size / self.upm


METRICS = {w: Outfit(w) for w in (400, 600, 700)}
_used: set[tuple[str, int]] = set()


def measure(s: str, size: float, weight: int = 400, family: str = "o", ls: float = 0.0) -> float:
    base = len(s) * 0.6 * size if family == "p" else METRICS[weight].width(s, size)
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
    family: str = "o",
    anchor: str = "start",
    ls: float = 0.0,
    extra: str = "",
) -> str:
    _used.add((family, 400 if family == "p" else weight))
    a = f' text-anchor="{anchor}"' if anchor != "start" else ""
    sp = f' letter-spacing="{ls}"' if ls else ""
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" class="{family}" font-size="{size}" '
        f'font-weight="{weight}" fill="{fill}"{a}{sp}{extra}>{escape(s)}</text>'
    )


BASE_CSS = (
    ".o{font-family:'Outfit',system-ui,sans-serif}"
    ".p{font-family:'Plex',ui-monospace,monospace}"
    "@keyframes sway{0%,100%{transform:translateX(0) scaleY(1)}"
    "50%{transform:translateX(-24px) scaleY(1.06)}}"
    ".a1{transform-origin:center;animation:sway 12s ease-in-out infinite}"
    ".a2{transform-origin:center;animation:sway 16s ease-in-out infinite reverse}"
    "@keyframes twinkle{0%,100%{opacity:.22}50%{opacity:1}}"
    ".tw{animation:twinkle 2.8s ease-in-out infinite}"
    "@keyframes float{0%,100%{transform:translateY(0)}50%{transform:translateY(-6px)}}"
    ".fl{animation:float 4.6s ease-in-out infinite}"
    "@keyframes pulse{0%{transform:scale(1);opacity:.75}100%{transform:scale(2.7);opacity:0}}"
    ".pu{transform-box:fill-box;transform-origin:center;animation:pulse 1.9s ease-out infinite}"
    "@keyframes scan{from{transform:translateY(0)}to{transform:translateY(52px)}}"
    ".sc{animation:scan 2.4s ease-in-out infinite alternate}"
)


def svg(w: float, h: float, body: str, title: str) -> str:
    faces = "".join(FACES[k] for k in sorted(_used))
    _used.clear()
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img"><title>{escape(title)}</title>'
        f"<style>{faces}{BASE_CSS}</style>{body}</svg>"
    )


# ── Shared visual pieces ─────────────────────────────────────────────────────
def section_row(y: float, zone: str, line: str) -> str:
    label = ZONES[zone]
    lend = 40 + measure(label, 12, family="p") + 14
    return (
        f'<circle cx="44" cy="{y - 3:.1f}" r="3" fill="{MINT}"/>'
        + t(54, y + 1, label, 12, MINT, family="p")
        + f'<path d="M{lend + 14:.1f} {y - 3:.1f}H{W - 40}" stroke="{line}"/>'
    )


def starfield(points: list[tuple[float, float, float, float, str]]) -> str:
    return "".join(
        f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" class="tw" style="animation-delay:{d}s"/>'
        for x, y, r, d, c in points
    )


def bubble_path(x: float, y: float, w: float, h: float, radii: tuple[float, float, float, float]) -> str:
    tl, tr, br, bl = radii
    return (
        f"M{x + tl:.1f} {y}H{x + w - tr:.1f}A{tr} {tr} 0 0 1 {x + w:.1f} {y + tr}"
        f"V{y + h - br}A{br} {br} 0 0 1 {x + w - br:.1f} {y + h}H{x + bl:.1f}"
        f"A{bl} {bl} 0 0 1 {x:.1f} {y + h - bl}V{y + tl}A{tl} {tl} 0 0 1 {x + tl:.1f} {y}Z"
    )


# ── Panels ───────────────────────────────────────────────────────────────────
def build_hero() -> str:
    H = 392
    stars = [
        (78, 66, 1.3, 0.2, TEXT),
        (164, 34, 1.6, 0.9, TEXT),
        (248, 72, 1.1, 1.5, CYAN),
        (332, 38, 1.4, 0.4, TEXT),
        (418, 62, 1.2, 2.0, MINT),
        (512, 28, 1.6, 1.1, TEXT),
        (606, 54, 1.3, 0.6, VIOLET),
        (686, 32, 1.5, 1.7, TEXT),
        (742, 74, 1.4, 0.3, MINT),
        (802, 42, 1.8, 1.3, TEXT),
        (838, 86, 1.2, 2.2, CYAN),
    ]
    # Small constellation on upper right
    constellation = (
        '<path d="M686 32 L742 74 L802 42 L838 86" fill="none" '
        'stroke="#38BDF8" stroke-opacity=".28" stroke-width="1" stroke-dasharray="2 3"/>'
    )

    # Fit name cleanly on the left of the at-a-glance card (x=40..576 => 536px max)
    name_size = 44
    while measure(NAME, name_size, 700, ls=-0.9) > 532 and name_size > 34:
        name_size -= 1

    tag = wrap(TAGLINE, 17, 520)

    card = [
        f'<rect x="596.5" y="218.5" width="243" height="132" rx="18" '
        f'fill="#101B38" stroke="#284073"/>',
        t(616, 245, "at a glance", 11, MUTED, family="p"),
    ]
    for k, (label, value) in enumerate(AT_A_GLANCE):
        card += [
            t(616, 276 + 27 * k, label, 13, MUTED),
            t(820, 276 + 27 * k, value, 13, TEXT, 600, anchor="end"),
        ]
    dot_x = 820 - measure(STATUS, 13, 600) - 12
    card += [
        t(616, 330, "Status", 13, MUTED),
        t(820, 330, STATUS, 13, MINT, 600, anchor="end"),
        f'<circle cx="{dot_x:.1f}" cy="326" r="4" fill="{MINT}" class="pu"/>',
        f'<circle cx="{dot_x:.1f}" cy="326" r="4" fill="{MINT}"/>',
    ]

    body = [
        "<defs>"
        f'<clipPath id="hero-clip"><rect width="{W}" height="{H}" rx="24"/></clipPath>'
        '<linearGradient id="sky-bg" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{VOID}"/>'
        f'<stop offset="46%" stop-color="#0B132B"/>'
        f'<stop offset="100%" stop-color="{NEBULA}"/>'
        "</linearGradient>"
        '<linearGradient id="aurora-g1" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="{VIOLET}" stop-opacity="0"/>'
        f'<stop offset="22%" stop-color="{VIOLET}" stop-opacity=".42"/>'
        f'<stop offset="52%" stop-color="{MINT}" stop-opacity=".55"/>'
        f'<stop offset="80%" stop-color="{CYAN}" stop-opacity=".38"/>'
        f'<stop offset="100%" stop-color="{CYAN}" stop-opacity="0"/>'
        "</linearGradient>"
        '<linearGradient id="aurora-g2" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="{CYAN}" stop-opacity="0"/>'
        f'<stop offset="30%" stop-color="{MINT}" stop-opacity=".35"/>'
        f'<stop offset="68%" stop-color="{VIOLET}" stop-opacity=".46"/>'
        f'<stop offset="100%" stop-color="{ROSE}" stop-opacity="0"/>'
        "</linearGradient>"
        '<filter id="aurora-blur" x="-15%" y="-35%" width="130%" height="170%">'
        '<feGaussianBlur stdDeviation="14"/>'
        "</filter>"
        "</defs>",
        '<g clip-path="url(#hero-clip)">',
        f'<rect width="{W}" height="{H}" fill="url(#sky-bg)"/>',
        # Soft Aurora Borealis curtains
        '<g class="a1" filter="url(#aurora-blur)">'
        '<path d="M-40 124 C120 34, 290 132, 470 64 C640 2, 760 98, 940 48 '
        'L940 134 C750 156, 610 88, 450 138 C280 184, 120 112, -40 162 Z" '
        'fill="url(#aurora-g1)"/>'
        "</g>",
        '<g class="a2" filter="url(#aurora-blur)">'
        '<path d="M-20 88 C170 144, 340 36, 540 94 C700 136, 800 54, 920 82 '
        'L920 148 C770 124, 660 168, 510 138 C320 100, 160 176, -20 136 Z" '
        'fill="url(#aurora-g2)"/>'
        "</g>",
        # Crisp starfield + subtle constellation
        constellation,
        starfield(stars),
        t(40, 42, SKY_NOTE, 12, MUTED, family="p"),
        # Layered polar ridge silhouette separating sky & profile zone
        '<path d="M0 152 L115 118 L215 142 L352 104 L478 138 L612 108 L740 136 L880 112 V186 H0 Z" '
        'fill="#121F42" opacity=".78"/>',
        f'<path d="M0 162 L148 134 L276 154 L424 126 L568 150 L718 128 L880 148 V{H} H0 Z" '
        f'fill="{NEBULA}"/>',
        # Thin glowing aurora rim along the lower ridge
        '<path d="M0 162 L148 134 L276 154 L424 126 L568 150 L718 128 L880 148" '
        f'fill="none" stroke="{MINT}" stroke-opacity=".28" stroke-width="1.2"/>',
        section_row(198, "profile", "#1E2E58"),
        t(40, 266, NAME, name_size, TEXT, 700, ls=-0.9),
        "".join(t(40, 304 + 26 * k, line, 17, SOFT) for k, line in enumerate(tag)),
        "".join(card),
        f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="23.5" fill="none" stroke="#1E2E58"/>',
        "</g>",
    ]
    return svg(W, H, "".join(body), f"{NAME}: {TAGLINE} Status: {STATUS}.")


def build_button(label: str, filled: bool) -> str:
    w, h = round(measure(label, 15, 600)) + 48, 46
    if filled:
        fill, stroke, ink = MINT, MINT, INK
    else:
        fill, stroke, ink = HORIZON, "#36548F", TEXT
    body = (
        f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="22" '
        f'fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'
        + t(w / 2, 29, label, 15, ink, 600, anchor="middle")
    )
    return svg(w, h, body, label)


def build_about() -> str:
    lines = wrap(ABOUT, 16.5, 468)
    text_bottom = 104 + 27 * (len(lines) - 1)

    orbs = []
    centers = [(584, 126), (688, 154), (792, 126)]
    for k, ((value, label, accent), (cx, cy)) in enumerate(zip(ORBS, centers)):
        vsize = 21 if len(value) <= 4 else (18 if len(value) <= 6 else 15.5)
        orbs.append(
            f'<g class="fl" style="animation-duration:{4.2 + 0.6 * k:.1f}s;animation-delay:{0.7 * k:.1f}s">'
            f'<circle cx="{cx}" cy="{cy}" r="47" fill="#111E3F" stroke="{accent}" stroke-opacity=".55" stroke-width="1.5"/>'
            f'<circle cx="{cx}" cy="{cy}" r="41" fill="none" stroke="{accent}" stroke-opacity=".18" stroke-dasharray="3 4"/>'
            + t(cx, cy + 3, value, vsize, accent, 700, anchor="middle")
            + t(cx, cy + 21, label, 10, MUTED, anchor="middle")
            + "</g>"
        )

    # Core stack pills (auto-wrap cleanly if needed)
    stack_y = max(text_bottom + 36, 224)
    pills = [t(40, stack_y, "core stack", 11, MUTED, family="p")]
    px, py = 40.0, stack_y + 14
    for item in STACK:
        pw = measure(item, 13, 600) + 28
        if px + pw > W - 40:
            px = 40.0
            py += 38
        pills.append(
            f'<rect x="{px:.1f}" y="{py:.1f}" width="{pw:.1f}" height="30" rx="15" '
            f'fill="{PILL_BG}" stroke="{PILL_LINE}"/>'
            + t(px + pw / 2, py + 19.5, item, 13, SOFT, 600, anchor="middle")
        )
        px += pw + 10

    H = int(py + 30 + 30)
    ambient = [
        (536, 68, 1.4, 0.3, MINT),
        (638, 76, 1.2, 1.4, VIOLET),
        (742, 66, 1.3, 2.1, CYAN),
        (838, 206, 1.3, 0.8, MINT),
    ]
    body = [
        "<defs>"
        f'<clipPath id="about-clip"><rect width="{W}" height="{H}" rx="24"/></clipPath>'
        '<radialGradient id="about-glow" cx="76%" cy="20%" r="48%">'
        f'<stop offset="0%" stop-color="{VIOLET}" stop-opacity=".18"/>'
        f'<stop offset="55%" stop-color="{MINT}" stop-opacity=".07"/>'
        f'<stop offset="100%" stop-color="{NEBULA}" stop-opacity="0"/>'
        "</radialGradient>"
        "</defs>",
        '<g clip-path="url(#about-clip)">',
        f'<rect width="{W}" height="{H}" fill="{NEBULA}"/>',
        f'<rect width="{W}" height="{H}" fill="url(#about-glow)"/>',
        starfield(ambient),
        section_row(48, "about", "#1E2E58"),
        "".join(t(40, 102 + 27 * k, line, 16.5, SOFT) for k, line in enumerate(lines)),
        "".join(orbs),
        "".join(pills),
        f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="23.5" fill="none" stroke="#1E2E58"/>',
        "</g>",
    ]
    return svg(W, H, "".join(body), about_alt())


def build_heading(zone: str, meta: str, theme: str) -> str:
    H = 54
    pal = HEADING_THEMES[theme]
    label = ZONES[zone]
    lw = measure(label, 22, 700)
    mw = measure(meta, 12, family="p")
    line_start = 24 + lw + 18
    line_end = W - 12 - mw - 18
    body = (
        f'<circle cx="10" cy="28" r="4" fill="{pal["label"]}"/>'
        + t(24, 35, label, 22, pal["title"], 700, ls=-0.4)
        + f'<path d="M{line_start:.1f} 28H{line_end:.1f}" stroke="{pal["line"]}" stroke-width="1.2"/>'
        + t(W - 12, 32, meta, 12, pal["meta"], family="p", anchor="end")
    )
    return svg(W, H, body, f"{label}: {meta}")


# ── Project Card Artwork ─────────────────────────────────────────────────────
def art(kind: str) -> str:
    if kind == "nutridish":
        # Stylized food plate inside AI vision bounding box + animated aurora scan line + macro gauges
        return (
            f'<rect x="18" y="8" width="124" height="84" rx="14" fill="#111F42" stroke="{CARD_LINE}"/>'
            # Dish / bowl illustration
            f'<circle cx="62" cy="50" r="26" fill="#0B1530" stroke="{MINT}" stroke-width="1.5"/>'
            f'<circle cx="62" cy="50" r="18" fill="#172A54" stroke="{CYAN}" stroke-opacity=".55" stroke-width="1.2"/>'
            f'<circle cx="56" cy="45" r="4.5" fill="{MINT}" opacity=".85"/>'
            f'<circle cx="68" cy="47" r="3.5" fill="{VIOLET}" opacity=".9"/>'
            f'<circle cx="61" cy="57" r="4" fill="{ROSE}" opacity=".85"/>'
            # Vision corner brackets
            f'<path d="M32 32V22H42M82 22H92V32M32 68V78H42M82 78H92V68" '
            f'fill="none" stroke="{MINT}" stroke-width="1.8" stroke-linecap="round"/>'
            # Animated scan laser
            f'<line x1="34" y1="24" x2="90" y2="24" stroke="{MINT}" stroke-width="1.8" class="sc"/>'
            # Macro progress bars on right side
            f'<rect x="100" y="28" width="32" height="6" rx="3" fill="#1D3363"/>'
            f'<rect x="100" y="28" width="25" height="6" rx="3" fill="{MINT}"/>'
            f'<rect x="100" y="44" width="32" height="6" rx="3" fill="#1D3363"/>'
            f'<rect x="100" y="44" width="19" height="6" rx="3" fill="{CYAN}"/>'
            f'<rect x="100" y="60" width="32" height="6" rx="3" fill="#1D3363"/>'
            f'<rect x="100" y="60" width="28" height="6" rx="3" fill="{VIOLET}"/>'
            f'<circle cx="130" cy="76" r="3" fill="{MINT}" class="tw"/>'
        )
    if kind == "fundus":
        # High-resolution retinal fundus circle + glowing micro-vessels + segmentation ROI box
        vessels = (
            "M100 50C86 36 72 28 54 26M100 50C86 64 72 72 54 74"
            "M100 50C88 45 78 44 68 46M100 50C88 55 78 56 68 54"
            "M66 32C60 26 54 21 48 16M66 68C60 74 54 79 48 84"
            "M100 50C106 38 110 28 112 14M100 50C106 62 110 74 112 86"
            "M58 31C52 36 46 38 38 38M58 69C52 64 46 62 38 62"
        )
        return (
            f'<circle cx="80" cy="50" r="45" fill="#111F42" stroke="#284073" stroke-width="1.5"/>'
            f'<circle cx="64" cy="52" r="6" fill="{VOID}"/>'
            f'<path d="{vessels}" fill="none" stroke="{MINT}" stroke-width="1.6" stroke-linecap="round"/>'
            f'<circle cx="100" cy="50" r="8" fill="{VIOLET}" opacity=".88"/>'
            f'<rect x="34" y="24" width="32" height="32" rx="4" fill="none" '
            f'stroke="{CYAN}" stroke-dasharray="3 3" opacity=".8"/>'
            f'<circle cx="50" cy="40" r="2.5" fill="{CYAN}" class="pu"/>'
        )
    if kind == "fairml":
        # ROC curve + SHAP diverging attribution bars
        return (
            f'<rect x="14" y="8" width="132" height="84" rx="14" fill="#111F42" stroke="{CARD_LINE}"/>'
            # ROC Curve box (left half)
            f'<path d="M26 76H76M26 76V22" stroke="#2E477C" stroke-width="1.2"/>'
            f'<line x1="26" y1="76" x2="74" y2="24" stroke="#475E8E" stroke-dasharray="3 3" stroke-width="1"/>'
            f'<path d="M26 76 C28 38, 42 26, 74 24" fill="none" stroke="{MINT}" stroke-width="2.2" stroke-linecap="round"/>'
            f'<circle cx="38" cy="36" r="3.2" fill="{MINT}"/>'
            f'<circle cx="38" cy="36" r="3.2" fill="{MINT}" class="pu"/>'
            # SHAP feature attribution bars (right half)
            f'<line x1="112" y1="22" x2="112" y2="76" stroke="#36548F" stroke-width="1.2"/>'
            f'<rect x="112" y="27" width="24" height="7" rx="3.5" fill="{MINT}"/>'
            f'<rect x="92" y="40" width="20" height="7" rx="3.5" fill="{VIOLET}"/>'
            f'<rect x="112" y="53" width="18" height="7" rx="3.5" fill="{CYAN}"/>'
            f'<rect x="98" y="66" width="14" height="7" rx="3.5" fill="{ROSE}"/>'
        )
    raise ValueError(f"Unknown artwork kind: {kind}")


def chat_art(chat: list[tuple[str, str]]) -> str:
    """Two medical symptom/booking bubbles + glowing FAISS vector dots."""
    (msg1, tag1), (msg2, tag2) = chat
    parts = []
    b1 = measure(msg1, 12.5) + 24
    parts.append(
        f'<path d="{bubble_path(34, 24, b1, 30, (14, 14, 14, 4))}" fill="#132248" stroke="#284073"/>'
        + t(46, 43.5, msg1, 12.5, TEXT)
    )
    c1 = measure(tag1, 10.5, 600) + 18
    parts.append(
        f'<rect x="{34 + b1 + 8:.1f}" y="29" width="{c1:.1f}" height="20" rx="10" fill="{MINT}"/>'
        + t(34 + b1 + 8 + c1 / 2, 42.5, tag1, 10.5, INK, 600, anchor="middle")
    )

    b2 = measure(msg2, 12.5) + 24
    x2 = CW - 34 - b2
    parts.append(
        f'<path d="{bubble_path(x2, 64, b2, 30, (14, 14, 4, 14))}" fill="#132248" stroke="#284073"/>'
        + t(x2 + 12, 83.5, msg2, 12.5, TEXT)
    )
    c2 = measure(tag2, 10.5, 600) + 18
    parts.append(
        f'<rect x="{x2 - 8 - c2:.1f}" y="69" width="{c2:.1f}" height="20" rx="10" fill="{VIOLET}"/>'
        + t(x2 - 8 - c2 / 2, 82.5, tag2, 10.5, "#140A2E", 600, anchor="middle")
    )

    # Vector similarity dot strip
    colors = [MINT, CYAN, VIOLET, "#36548F"]
    n_dots = 26
    x0 = (CW - (n_dots - 1) * 10) / 2
    parts.append(
        "".join(
            f'<circle cx="{x0 + 10 * i:.1f}" cy="116" r="2.5" fill="{colors[(i * 3) % 4]}" '
            f'class="tw" style="animation-delay:{(i * 5) % 24 * 0.1:.1f}s"/>'
            for i in range(n_dots)
        )
    )
    return "".join(parts)


def build_card(p: dict, desc_lines: int) -> str:
    lines = wrap(p["desc"], 13.8, CW - 48)
    metric_y = 212 + 21 * (desc_lines - 1) + 46
    H = metric_y + 46
    illo = (
        chat_art(p["chat"])
        if p["art"] == "chat"
        else f'<g transform="translate({(CW - 176) / 2:.1f} 18) scale(1.1)">{art(p["art"])}</g>'
    )
    metrics = []
    x = 24.0
    for k, (value, label) in enumerate(p["metrics"]):
        vsize = 24 if len(value) <= 7 else 20
        metrics.append(
            t(x, metric_y, value, vsize, MINT if k == 0 else TEXT, 700)
            + t(x, metric_y + 20, label, 12, MUTED)
        )
        x += max(measure(value, vsize, 700), measure(label, 12)) + 28

    body = [
        f'<rect x=".5" y=".5" width="{CW - 1}" height="{H - 1}" rx="20" fill="{CARD}" stroke="{CARD_LINE}"/>',
        f'<path d="M24 1 H{CW - 24}" stroke="{MINT}" stroke-opacity=".22" stroke-width="1.2"/>',
        illo,
        t(24, 158, p["caption"], 12, VIOLET, 600),
        t(24, 186, p["title"], 20, TEXT, 700),
        "".join(t(24, 212 + 21 * k, line, 13.8, MUTED) for k, line in enumerate(lines)),
        "".join(metrics),
    ]
    stats = ", ".join(f"{v} {lab}" for v, lab in p["metrics"])
    return svg(CW, H, "".join(body), f"{p['title']}: {p['desc']} {stats}.")


def build_footer() -> str:
    H = 92
    stars = [
        (72, 26, 1.3, 0.2, TEXT),
        (190, 62, 1.2, 1.1, MINT),
        (696, 28, 1.3, 0.7, CYAN),
        (812, 60, 1.5, 1.6, VIOLET),
    ]
    body = [
        "<defs>"
        f'<clipPath id="foot-clip"><rect width="{W}" height="{H}" rx="20"/></clipPath>'
        '<linearGradient id="foot-grad" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="{VIOLET}" stop-opacity=".24"/>'
        f'<stop offset="50%" stop-color="{MINT}" stop-opacity=".35"/>'
        f'<stop offset="100%" stop-color="{CYAN}" stop-opacity=".24"/>'
        "</linearGradient>"
        "</defs>",
        '<g clip-path="url(#foot-clip)">',
        f'<rect width="{W}" height="{H}" fill="{VOID}"/>',
        '<path d="M0 78 C220 48, 440 94, 660 56 C760 40, 820 52, 880 46 V92 H0 Z" '
        'fill="url(#foot-grad)"/>',
        starfield(stars),
        t(W / 2, 52, FOOTER, 14, SOFT, 600, anchor="middle"),
        f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="19.5" fill="none" stroke="#1E2E58"/>',
        "</g>",
    ]
    return svg(W, H, "".join(body), FOOTER)


def about_alt() -> str:
    facts = ", ".join(f"{value} {label}" for value, label, _ in ORBS)
    return f"About me: {ABOUT} {facts}. Core stack: {', '.join(STACK)}."


def sync_readme_alt() -> None:
    """Keep the README alt text for the about panel in sync with CONTENT."""
    readme = ROOT / "README.md"
    if not readme.exists():
        return
    text = readme.read_text(encoding="utf-8")
    alt = escape(about_alt(), quote=True)
    new, n = re.subn(
        r'(src="\./assets/aurora/about\.svg"[^>]*?alt=")[^"]*(")',
        lambda m: m.group(1) + alt + m.group(2),
        text,
    )
    if n == 1 and new != text:
        readme.write_text(new, encoding="utf-8")
        print("updated README.md alt text")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    desc_lines = max(len(wrap(p["desc"], 13.8, CW - 48)) for p in PROJECTS)
    files = {
        "hero.svg": build_hero(),
        "about.svg": build_about(),
        **{
            f"heading-{slug}-{theme}.svg": build_heading(zone, meta, theme)
            for slug, zone, meta in HEADINGS
            for theme in HEADING_THEMES
        },
        "footer.svg": build_footer(),
    }
    for slug, label, filled in BUTTONS:
        files[f"btn-{slug}.svg"] = build_button(label, filled)
    for p in PROJECTS:
        files[f"card-{p['slug']}.svg"] = build_card(p, desc_lines)

    for name, content in files.items():
        (OUT / name).write_text(content, encoding="utf-8")
        print(f"wrote assets/aurora/{name} ({len(content) // 1024} KB)")
    sync_readme_alt()


if __name__ == "__main__":
    main()
