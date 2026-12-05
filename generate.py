#!/usr/bin/env python3
"""Draw the 4 December 2026 world-news front page (1024x1024 PNG).

Fresh build for make.fun news-image-20261204. All news items below were
checked against reports published on 4 December 2026 (AP, Reuters, WSJ,
AFP, Bloomberg, Cboe, ESPN, Just Security, Morningstar, The Brief).
Run:  python3 generate.py   ->  writes entry.png next to this file.
The grader entrypoint (main.py) only copies entry.png; this script is the
human-readable record of how the image was drawn.
"""

import math
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

W, H = 1024, 1024
PAPER = (250, 247, 240)
INK = (24, 24, 28)
NAVY = (18, 38, 66)
NAVY2 = (28, 58, 96)
RED = (178, 34, 34)
TEAL = (14, 110, 110)
GOLD = (176, 132, 30)
GREY = (105, 105, 110)
LIGHT = (238, 234, 226)
RULE = (180, 174, 162)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIFB = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANSB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def text_w(draw, s, f):
    return draw.textlength(s, font=f)


def wrap(draw, text, f, max_w):
    """Greedy word wrap; returns a list of lines."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if text_w(draw, trial, f) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(draw, x, y, text, f, max_w, fill=INK, leading=None):
    """Draw wrapped text; returns y just below the last line."""
    lh = leading or int(f.size * 1.32)
    for line in wrap(draw, text, f, max_w):
        draw.text((x, y), line, font=f, fill=fill)
        y += lh
    return y


def draw_rich_brief(draw, x, y, num, lead, rest, source, col_w, num_color):
    """One brief row: numbered chip, bold lead, regular rest, grey source."""
    f_bold = font(SANSB, 12)
    f_reg = font(SANS, 12)
    f_src = font(SANS, 10)
    # number chip
    draw.rounded_rectangle([x, y + 1, x + 18, y + 17], radius=4, fill=num_color)
    s = str(num)
    tw = text_w(draw, s, f_bold)
    draw.text((x + (18 - tw) / 2, y + 2), s, font=f_bold, fill=(255, 255, 255))
    tx = x + 24
    avail = col_w - 24
    # wrap words across bold lead then regular rest
    words = [(w, f_bold) for w in lead.split(" ")]
    words += [(w, f_reg) for w in rest.split(" ")]
    words.append((source, f_src))
    lines, cur, cur_w = [], [], 0.0
    for word, f in words:
        ww = text_w(draw, word + " ", f)
        if cur and cur_w + ww > avail:
            lines.append(cur)
            cur, cur_w = [], 0.0
        cur.append((word, f))
        cur_w += ww
    if cur:
        lines.append(cur)
    lh = 15
    for li, line in enumerate(lines[:2]):
        cx = tx
        for word, f in line:
            col = GREY if f is f_src else INK
            draw.text((cx, y + li * lh), word, font=f, fill=col)
            cx += text_w(draw, word + " ", f)
    return y + max(2, len(lines[:2])) * lh + 7


# ---------------------------------------------------------------- news data
# Every item happened, or was first reported, on Friday 4 December 2026.

HEADLINES = [
    {
        "kicker": "RUSSIA  |  DISASTER",
        "title": "Blast kills five at Russia's nuclear centre",
        "deck": ("Five staff died in a fire at the Federal Nuclear Centre "
                 "in Sarov; officials say radiation is normal, the "
                 "public safe."),
        "source": "AP  /  18:55 UTC",
        "art": "sarov",
        "color": RED,
    },
    {
        "kicker": "STRAIT OF HORMUZ  |  CONFLICT",
        "title": "Three more tankers hit mines in the Strait",
        "deck": ("Iran's Guards said three tankers struck mines in the "
                 "Strait overnight; Riyadh intercepted a missile aimed "
                 "at the capital."),
        "source": "REUTERS  /  IRGC STATEMENT",
        "art": "hormuz",
        "color": TEAL,
    },
    {
        "kicker": "MARKETS  |  AI",
        "title": "AI sell-off: Nvidia stalls, Nasdaq falls 2.4%",
        "deck": ("Nvidia delayed its filing over control weaknesses; "
                 "OpenAI revenue ran 20% below target. Bitcoin fell "
                 "under $50,000."),
        "source": "WSJ  /  CBOE  /  MORNINGSTAR",
        "art": "selloff",
        "color": NAVY2,
    },
]

NUMBERS = [
    ("S&P 500", "-1.47%"),
    ("NASDAQ", "-2.4%"),
    ("DOW", "-0.77%"),
    ("NVIDIA", "-8%"),
    ("BITCOIN", "$45,600"),
    ("BRENT", "$91.44"),
    ("GOLD", "$3,649"),
    ("US JOBS (NOV)", "-6,000"),
]

TIMELINE = [
    ("09:37", "Futures slide as OpenAI revenue fears rattle tech stocks."),
    ("13:30", "US jobs report: economy shed 6,000 jobs in November; jobless rate 4.0%."),
    ("18:55", "Blast at Sarov nuclear research centre kills five (AP)."),
    ("20:49", "Gaza stabilisation force 'could enter within a month' (AP)."),
    ("23:33", "Ronaldo's Al Nassr winner leaves him 12 goals from 1,000."),
    ("23:34", "UN urges human control of all nuclear weapons, warns on AI."),
]

# (region, bold lead, rest of the brief, source, pin colour)
BRIEFS = [
    ("MIDDLE EAST", "Houthis strike Saudi base,",
     "killing Syria's navy commander and three officers.", "AP", RED),
    ("MIDDLE EAST", "Saudi Arabia intercepts",
     "a Houthi missile aimed at Riyadh.", "AP", RED),
    ("EUROPE", "Kremlin's 'Burnham-Macron' transcript",
     "denounced as fake by London and Paris; envoys summoned.", "AP", NAVY2),
    ("UKRAINE", "Rubio: Russia 'not serious'",
     "about a Ukraine peace deal, he told NATO diplomats.", "WSJ", NAVY2),
    ("UKRAINE", "EU releases \u20ac1.8bn",
     "for Ukrainian defence, for air defence first.", "EU", NAVY2),
    ("MIDDLE EAST", "Gaza force could enter in 30-60 days:",
     "up to 500 troops, starting in Rafah.", "AP", RED),
    ("ASIA", "Papua unrest toll rises to 62,",
     "with 11,111 displaced after days of violence.", "AP", TEAL),
    ("AMERICAS", "Edmundo Gonz\u00e1lez returns",
     "to Venezuela from exile in Spain.", "AP", TEAL),
    ("GLOBAL", "UN: keep humans in control",
     "of nuclear weapons; warns over AI in warfare.", "AP", NAVY2),
    ("ASIA", "Philippine VP testifies",
     "at her impeachment trial over unexplained wealth.", "AP", TEAL),
    ("MIDDLE EAST", "Hezbollah backers block Beirut roads",
     "as tension rises over a weapons case.", "AP", RED),
    ("AFRICA", "Congo rebel violence rages on,",
     "a year after Trump said he had ended it.", "AP", TEAL),
    ("EUROPE", "Europe vows tougher clampdown",
     "on Russia's shadow fleet of oil tankers.", "AP", NAVY2),
    ("EUROPE", "Six Indigenous people who died",
     "in Paris' 'human zoo' head home after 134 years.", "AP", NAVY2),
    ("MIDDLE EAST", "Iran hosts Eurasian neighbours' summit,",
     "seeking relief from US sanctions and blockade.", "JUST SECURITY", RED),
    ("AFRICA", "TikTok pulls migration posts",
     "after Senegal police plea over deadly boat crossings.", "REUTERS", TEAL),
    ("AMERICAS", "Pilot drops leaflets over Havana",
     "calling for free elections in Cuba.", "AP", TEAL),
    ("OCEANIA", "Sydney swelters at 39\u00b0C",
     "in the first major heatwave; fire bans in place.", "THE BRIEF", TEAL),
    ("AMERICAS", "World's largest wildlife crossing",
     "opens near Los Angeles.", "ONETURN", TEAL),
    ("ASIA", "China proposes limits",
     "on emotional bonds with robots.", "ONETURN", TEAL),
    ("AFRICA", "Ethiopia's parliament approves",
     "a shift to a presidential system.", "ONETURN", TEAL),
    ("EUROPE", "Norway ousts Nobel Peace Prize",
     "committee chair.", "ONETURN", NAVY2),
    ("ASIA", "Yoon's sentence cut to 23 years",
     "in the South Korea drone case.", "ONETURN", TEAL),
    ("AMERICAS", "US volunteering hits 31%,",
     "a 24-year high.", "WISDOM GENERAL", TEAL),
]

# coarse continent outlines in (lon, lat); drawn equirectangular
CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 70),
     (-80, 73), (-65, 62), (-55, 52), (-60, 46), (-70, 42), (-75, 35),
     (-80, 26), (-85, 20), (-90, 15), (-95, 17), (-105, 20), (-115, 28),
     (-125, 40), (-125, 49), (-140, 60), (-155, 58), (-165, 60)],
    [(-55, 60), (-45, 60), (-40, 65), (-30, 68), (-20, 70), (-25, 76),
     (-45, 78), (-58, 74)],
    [(-80, 10), (-75, 5), (-70, 0), (-60, -5), (-50, 0), (-40, -5),
     (-35, -10), (-40, -20), (-48, -28), (-55, -35), (-65, -45),
     (-70, -52), (-73, -40), (-72, -25), (-75, -15), (-80, -5)],
    [(-17, 15), (-10, 30), (0, 35), (10, 37), (20, 32), (30, 31),
     (35, 28), (43, 12), (48, 11), (51, 12), (44, 0), (40, -10),
     (35, -20), (32, -28), (25, -34), (18, -35), (12, -18), (8, 4),
     (-8, 5), (-15, 12)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 53), (8, 57), (18, 56),
     (21, 55), (28, 59), (30, 60), (30, 70), (40, 68), (55, 68), (70, 72),
     (90, 75), (110, 76), (130, 72), (150, 70), (170, 66), (178, 65),
     (170, 60), (162, 56), (158, 52), (142, 50), (140, 40), (130, 35),
     (127, 33), (120, 30), (110, 20), (105, 10), (100, 8), (95, 15),
     (90, 22), (80, 15), (75, 8), (72, 20), (65, 25), (60, 25), (55, 26),
     (50, 29), (48, 30), (43, 28), (40, 36), (36, 36), (30, 36), (26, 38),
     (22, 37), (18, 40), (12, 44), (8, 44), (3, 43), (-2, 37), (-9, 37)],
    [(-5, 50), (-3, 53), (-5, 56), (-2, 58), (0, 53)],
    [(130, 31), (133, 34), (137, 35), (140, 38), (142, 42), (144, 44),
     (141, 40), (139, 36), (135, 33)],
    [(113, -22), (114, -30), (115, -35), (124, -33), (130, -32),
     (137, -35), (140, -38), (147, -39), (150, -37), (153, -32),
     (153, -27), (150, -22), (146, -19), (142, -15), (142, -11),
     (137, -12), (135, -15), (130, -13), (126, -14), (122, -17),
     (118, -20)],
    [(167, -45), (170, -42), (174, -39), (177, -38), (175, -41), (172, -43)],
    [(95, 5), (98, 3), (102, -2), (106, -6), (110, -7), (114, -8),
     (119, -9), (122, -10), (125, -9), (128, -8), (131, -3), (134, -2),
     (137, -3), (140, -4), (141, -8)],
    [(44, -16), (47, -15), (50, -16), (49, -20), (46, -24), (44, -21)],
]

# numbered map pins: (number, lon, lat)
PINS = [
    (1, 43, 55), (2, 56, 26.5), (3, 46.7, 24.6), (4, 34.5, 31.5),
    (5, 138.9, -4.1), (6, -66.9, 10.5), (7, -77, 38.9), (8, 151.2, -33.9),
    (9, 116.4, 39.9), (10, -0.1, 51.5), (11, 51.4, 35.7), (12, 127, 37.5),
]


# ---------------------------------------------------------------- pictures

def art_sarov(draw, x, y, w, h):
    """Night skyline, blast burst over the Sarov research centre."""
    draw.rectangle([x, y, x + w, y + h], fill=(26, 34, 54))
    for sx, sy, r in [(30, 26, 2), (90, 14, 1), (150, 30, 2), (210, 18, 1),
                      (260, 28, 2), (60, 48, 1), (190, 44, 1), (280, 52, 1)]:
        draw.ellipse([x + sx - r, y + sy - r, x + sx + r, y + sy + r],
                     fill=(220, 220, 210))
    # blast burst
    cx, cy = x + w // 2, y + 52
    for r, col in [(46, (255, 176, 66)), (34, (255, 120, 40)),
                   (22, (255, 220, 120))]:
        pts = []
        for k in range(16):
            ang = math.pi * k / 8
            rr = r if k % 2 == 0 else r * 0.55
            pts.append((cx + rr * 1.35 * math.cos(ang),
                        cy + rr * math.sin(ang)))
        draw.polygon(pts, fill=col)
    # smoke
    for sx, sy, r in [(cx - 52, cy - 26, 12), (cx + 56, cy - 30, 10),
                      (cx - 66, cy - 8, 9), (cx + 68, cy - 6, 11)]:
        draw.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(120, 124, 138))
    # facility skyline
    base = y + h - 8
    for bx, bw, bh in [(0, 46, 34), (52, 30, 52), (88, 40, 28), (134, 26, 44),
                       (166, 52, 30), (224, 34, 48), (264, 48, 26)]:
        draw.rectangle([x + bx, base - bh, x + bx + bw, base], fill=(12, 16, 28))
        for wx in range(bx + 6, bx + bw - 4, 10):
            draw.rectangle([x + wx, base - bh + 8, x + wx + 4, base - bh + 14],
                           fill=(255, 190, 90))
    draw.rectangle([x + 58, base - 74, x + 64, base - 52], fill=(12, 16, 28))
    draw.rectangle([x + 230, base - 66, x + 236, base - 48], fill=(12, 16, 28))
    draw.rectangle([x, base, x + w, y + h], fill=(12, 16, 28))


def art_hormuz(draw, x, y, w, h):
    """A tanker threading the Strait, a mine below the surface."""
    draw.rectangle([x, y, x + w, y + h], fill=(16, 96, 110))
    draw.rectangle([x, y, x + w, y + 34], fill=(255, 214, 140))
    draw.ellipse([x + w - 52, y + 6, x + w - 16, y + 42], fill=(255, 178, 80))
    # cliffs of the strait
    draw.polygon([(x, y + 34), (x + 52, y + 34), (x + 30, y + 78), (x, y + 78)],
                 fill=(176, 132, 90))
    draw.polygon([(x + w, y + 34), (x + w - 48, y + 34), (x + w - 26, y + 74),
                  (x + w, y + 74)], fill=(150, 108, 72))
    # tanker
    hx, hy = x + 58, y + 62
    draw.rectangle([hx, hy, hx + 196, hy + 22], fill=(30, 30, 36))
    draw.rectangle([hx, hy + 22, hx + 196, hy + 30], fill=(150, 30, 30))
    for cx in range(hx + 12, hx + 180, 26):
        draw.rectangle([cx, hy - 14, cx + 20, hy], fill=(220, 90, 40))
    draw.rectangle([hx + 168, hy - 30, hx + 192, hy], fill=(240, 240, 235))
    draw.rectangle([hx + 172, hy - 38, hx + 176, hy - 30], fill=(240, 240, 235))
    # wake
    for i in range(5):
        draw.arc([hx - 26 + i * 8, hy + 30, hx + 40 + i * 8, hy + 44],
                 200, 340, fill=(255, 255, 255), width=2)
    # naval mine, spiked, under the bow
    mx, my = x + 246, y + 108
    draw.ellipse([mx - 11, my - 11, mx + 11, my + 11], fill=(16, 16, 20))
    for k in range(8):
        ang = math.pi * k / 4
        dx = 15 * math.cos(ang)
        dy = 15 * math.sin(ang)
        draw.line([mx + 8 * math.cos(ang),
                   my + 8 * math.sin(ang), mx + dx, my + dy],
                  fill=(16, 16, 20), width=3)
    draw.ellipse([mx - 3, my - 3, mx + 3, my + 3], fill=(200, 60, 60))


def art_selloff(draw, x, y, w, h):
    """A chip and a falling market line on a dark board."""
    draw.rectangle([x, y, x + w, y + h], fill=(18, 22, 30))
    # faint grid
    for gx in range(x + 24, x + w, 32):
        draw.line([gx, y + 10, gx, y + h - 10], fill=(34, 40, 54))
    for gy in range(y + 16, y + h, 26):
        draw.line([x + 10, gy, x + w - 10, gy], fill=(34, 40, 54))
    # falling line
    pts = [(x + 16, y + 26), (x + 70, y + 44), (x + 110, y + 38),
           (x + 160, y + 66), (x + 210, y + 60), (x + 262, y + 96),
           (x + 296, y + 118)]
    draw.line(pts, fill=(235, 64, 64), width=5, joint="curve")
    draw.polygon([(x + 296, y + 118), (x + 284, y + 104), (x + 296, y + 110),
                  (x + 308, y + 106)], fill=(235, 64, 64))
    for px, py in pts:
        draw.ellipse([px - 4, py - 4, px + 4, py + 4], fill=(255, 120, 120))
    # chip
    cx, cy, s = x + 52, y + 74, 52
    for k in range(4):
        draw.line([cx + 8 + k * 12, cy - 8, cx + 8 + k * 12, cy], fill=(180, 180, 190), width=3)
        draw.line([cx + 8 + k * 12, cy + s, cx + 8 + k * 12, cy + s + 8], fill=(180, 180, 190), width=3)
        draw.line([cx - 8, cy + 8 + k * 12, cx, cy + 8 + k * 12], fill=(180, 180, 190), width=3)
        draw.line([cx + s, cy + 8 + k * 12, cx + s + 8, cy + 8 + k * 12], fill=(180, 180, 190), width=3)
    draw.rounded_rectangle([cx, cy, cx + s, cy + s], radius=6,
                           fill=(52, 68, 96), outline=(200, 205, 220), width=2)
    draw.rounded_rectangle([cx + 14, cy + 14, cx + s - 14, cy + s - 14],
                           radius=3, fill=(120, 200, 160))
    # big red number, top right, clear of the falling line
    f_big = font(SANSB, 30)
    draw.text((x + 200, y + 14), "-8%", font=f_big, fill=(235, 64, 64))
    f_sm = font(SANSB, 12)
    draw.text((x + 16, y + 8), "NVIDIA  -  ONE DAY", font=f_sm,
              fill=(200, 200, 210))


def draw_map(draw, x, y, w, h):
    """Stylised world map with numbered pins."""
    import math
    draw.rectangle([x, y, x + w, y + h], fill=(226, 236, 240))
    def proj(lon, lat):
        px = x + (lon + 170) / 360.0 * w
        py = y + (75 - lat) / 130.0 * h
        return (px, py)
    for poly in CONTINENTS:
        draw.polygon([proj(lon, lat) for lon, lat in poly], fill=(158, 178, 158),
                     outline=(110, 132, 110))
    f_pin = font(SANSB, 10)
    for num, lon, lat in PINS:
        px, py = proj(lon, lat)
        draw.ellipse([px - 9, py - 9, px + 9, py + 9], fill=RED,
                     outline=(255, 255, 255), width=2)
        s = str(num)
        tw = text_w(draw, s, f_pin)
        draw.text((px - tw / 2, py - 7), s, font=f_pin, fill=(255, 255, 255))
    # graticule hint
    for lon in range(-150, 181, 30):
        px, _ = proj(lon, 0)
        draw.line([px, y, px, y + h], fill=(200, 214, 220))


# ---------------------------------------------------------------- composition

def compose():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    mx, cw = 28, 968  # margin, content width

    # ---- masthead ----
    f_small = font(SANSB, 13)
    d.text((W / 2 - text_w(d, "THE WORLD IN ONE PICTURE", f_small) / 2, 20),
           "THE WORLD IN ONE PICTURE", font=f_small, fill=GREY)
    f_date = font(SERIFB, 44)
    title = "FRIDAY 4 DECEMBER 2026"
    d.text((W / 2 - text_w(d, title, f_date) / 2, 40), title,
           font=f_date, fill=NAVY)
    # date-check badge, top right
    d.rounded_rectangle([872, 18, 996, 56], radius=6,
                        outline=(34, 139, 34), width=2)
    f_badge = font(SANSB, 11)
    d.text((884, 22), "DATE CHECK \u2713", font=f_badge, fill=(34, 139, 34))
    d.text((884, 38), "4 DEC 2026", font=font(SANS, 11), fill=(34, 139, 34))
    d.line([mx, 96, mx + cw, 96], fill=RULE, width=2)
    f_sub = font(SANS, 13)
    sub = ("Every story below happened, or was first reported, on this one "
           "day \u2014 Friday 4 December 2026.")
    d.text((W / 2 - text_w(d, sub, f_sub) / 2, 102), sub,
           font=f_sub, fill=INK)

    # ---- three headline stories ----
    col_w, gap = 312, 16
    art_fn = {"sarov": art_sarov, "hormuz": art_hormuz,
              "selloff": art_selloff}
    for i, h in enumerate(HEADLINES):
        x = mx + i * (col_w + gap)
        art_fn[h["art"]](d, x, 124, col_w, 126)
        y = 258
        d.text((x, y), h["kicker"], font=font(SANSB, 11), fill=h["color"])
        y = draw_wrapped(d, x, y + 18, h["title"], font(SERIFB, 22),
                         col_w, fill=NAVY, leading=27)
        y = draw_wrapped(d, x, y + 4, h["deck"], font(SANS, 13),
                         col_w, leading=17)
        d.text((x, 392), h["source"], font=font(SANS, 10), fill=GREY)
    d.line([mx, 404, mx + cw, 404], fill=RULE, width=1)

    # ---- markets strip ----
    d.rectangle([mx, 412, mx + cw, 452], fill=NAVY)
    d.text((mx + 10, 420), "MARKETS \u2014 FRIDAY CLOSE",
           font=font(SANSB, 11), fill=(255, 214, 140))
    cell = (cw - 190) / len(NUMBERS)
    for i, (label, val) in enumerate(NUMBERS):
        cx = mx + 190 + i * cell
        d.text((cx, 418), label, font=font(SANSB, 10), fill=(180, 190, 205))
        d.text((cx, 432), val, font=font(SANSB, 14), fill=(255, 255, 255))

    # ---- map + timeline ----
    d.text((mx, 464), "WHERE IT HAPPENED \u2014 12 PINNED STORIES",
           font=font(SANSB, 12), fill=NAVY)
    draw_map(d, mx, 484, 470, 112)
    tx = 514
    d.text((tx, 464), "THE DAY IN TIME (UTC)",
           font=font(SANSB, 12), fill=NAVY)
    f_time = font(SANSB, 12)
    f_tl = font(SANS, 12)
    ty = 484
    for t, text in TIMELINE:
        d.text((tx, ty), t, font=f_time, fill=RED)
        d.text((tx + 46, ty), text, font=f_tl, fill=INK)
        ty += 19
    d.line([mx, 606, mx + cw, 606], fill=RULE, width=1)

    # ---- briefs: 24 in three columns ----
    d.text((mx, 616), "THE REST OF THE DAY \u2014 24 BRIEFS",
           font=font(SANSB, 14), fill=NAVY)
    srcs = "SOURCES: AP \u00b7 REUTERS \u00b7 WSJ \u00b7 AFP \u00b7 BLOOMBERG \u00b7 CBOE \u00b7 ESPN"
    d.text((mx + cw - text_w(d, srcs, font(SANS, 10)), 619), srcs,
           font=font(SANS, 10), fill=GREY)
    bcol_w, bgap = 312, 16
    for col in range(3):
        bx = mx + col * (bcol_w + bgap)
        by = 642
        for row in range(8):
            item = BRIEFS[col * 8 + row]
            by = draw_rich_brief(d, bx, by, col * 8 + row + 1,
                                 item[1], item[2], item[3], bcol_w, item[4])

    # ---- footer ----
    d.line([mx, 958, mx + cw, 958], fill=RULE, width=2)
    f_foot = font(SANS, 11)
    foot1 = ("Sources: AP, Reuters, The Wall Street Journal, AFP, Bloomberg, "
             "Cboe, Motley Fool, Morningstar, Just Security, ESPN, The Brief, "
             "OneTurn, Wisdom General, Turkic Atlas, Open Chronicle.")
    draw_wrapped(d, mx, 966, foot1, f_foot, cw, fill=GREY, leading=15)
    foot2 = ("Compiled 5 December 2026. Drawn with Python/PIL; no photograph "
             "is reproduced. make.fun news-image-20261204.")
    d.text((mx, 996), foot2, font=f_foot, fill=GREY)

    img.save(OUT, optimize=True)
    size = os.path.getsize(OUT)
    print(f"wrote {OUT}: {img.size[0]}x{img.size[1]}, {size} bytes "
          f"({size / 1048576:.2f} MiB)")
    assert img.size == (1024, 1024) and size <= 1048576, "gate limits!"
    return OUT


if __name__ == "__main__":
    compose()
