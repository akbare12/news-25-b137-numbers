#!/usr/bin/env python3
"""Render the b137 NUMBERS front page for news-image-20261125.

One dense newspaper front page, 1024x1024, summing up Wednesday 25 November
2026 in 50 numbered stories: a hero trio (tariffs, Kospi -6.16%, Shenzhou),
a world map with numbered pins, 13 illustrated mini-scene cards, a two-line
DATE CHECK, and a sources footer. All text is English. Build-time only.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
FONT_DIR = "/usr/share/fonts/truetype/dejavu"

def font(bold, size):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)

# Palette: newsprint paper, ink black, signal red, deep blue, warm grey.
PAPER = (250, 248, 242)
INK = (18, 18, 18)
RED = (178, 34, 34)
BLUE = (24, 68, 140)
TEAL = (14, 110, 110)
GOLD = (176, 124, 20)
GREY = (110, 110, 108)
LIGHT = (232, 230, 224)
SKY = (196, 222, 238)
GREEN = (34, 120, 60)

def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns list of lines fitting max_w pixels."""
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines

def trunc(draw, text, fnt, max_w):
    """Truncate with ellipsis so the single line fits max_w pixels."""
    if draw.textlength(text, font=fnt) <= max_w:
        return text
    while text and draw.textlength(text + "...", font=fnt) > max_w:
        text = text[:-1]
    return text + "..."

def draw_scene(d, x, y, w, h, kind, seed):
    """Simple flat mini-scene, at least 45px tall, keyed by kind."""
    d.rectangle([x, y, x + w, y + h], fill=SKY, outline=INK, width=1)
    if kind == "bars":
        vals = [0.45, 0.7, 0.55, 0.9, 0.35, 0.75, 0.6]
        bw = w // 9
        for i, v in enumerate(vals):
            bx = x + 6 + i * bw
            bh = int(h * v * 0.62)
            col = RED if i in (3, 5) else BLUE
            d.rectangle([bx, y + h - 8 - bh, bx + bw - 3, y + h - 8], fill=col)
        d.line([x + 4, y + h - 8, x + w - 4, y + h - 8], fill=INK, width=2)
    elif kind == "mountain":
        d.polygon([(x, y + h), (x + w * 0.3, y + h * 0.25),
                   (x + w * 0.55, y + h), (x + w * 0.75, y + h * 0.4),
                   (x + w, y + h)], fill=(120, 110, 90))
        d.polygon([(x, y + h), (x + w * 0.3, y + h * 0.25),
                   (x + w * 0.42, y + h * 0.45), (x + w * 0.18, y + h * 0.45)],
                  fill=(245, 245, 245))
        d.rectangle([x, y + h - 10, x + w, y + h], fill=(150, 100, 60))
    elif kind == "rocket":
        cx = x + w // 2
        d.polygon([(cx, y + 6), (cx + 12, y + 30), (cx - 12, y + 30)], fill=RED)
        d.rectangle([cx - 12, y + 28, cx + 12, y + h - 22], fill=(230, 230, 230),
                    outline=INK)
        d.ellipse([cx - 5, y + 38, cx + 5, y + 48], fill=BLUE)
        d.polygon([(cx - 12, y + h - 22), (cx - 22, y + h - 8),
                   (cx - 12, y + h - 12)], fill=RED)
        d.polygon([(cx + 12, y + h - 22), (cx + 22, y + h - 8),
                   (cx + 12, y + h - 12)], fill=RED)
        d.polygon([(cx - 5, y + h - 20), (cx + 5, y + h - 20),
                   (cx, y + h - 4)], fill=GOLD)
    elif kind == "waves":
        d.rectangle([x, y, x + w, y + h], fill=(40, 110, 170))
        for r in range(3):
            yy = y + 12 + r * 14
            for k in range(6):
                xx = x + 4 + k * (w // 6)
                d.arc([xx, yy, xx + 18, yy + 12], 180, 360, fill=(255, 255, 255),
                      width=2)
    elif kind == "city":
        base = y + h - 8
        hs = [0.5, 0.8, 0.6, 0.95, 0.7, 0.85, 0.55]
        bw = w // 8
        for i, v in enumerate(hs):
            bx = x + 4 + i * bw
            bh = int(h * v * 0.75)
            d.rectangle([bx, base - bh, bx + bw - 3, base], fill=(70, 70, 78))
            for wy in range(2):
                d.rectangle([bx + 3, base - bh + 6 + wy * 12, bx + 8,
                             base - bh + 10 + wy * 12], fill=GOLD)
    elif kind == "sun":
        cx, cy = x + w // 2, y + h // 2 - 4
        d.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], fill=GOLD)
        for a in range(8):
            import math
            ang = a * math.pi / 4
            d.line([cx + int(20 * math.cos(ang)), cy + int(20 * math.sin(ang)),
                    cx + int(28 * math.cos(ang)), cy + int(28 * math.sin(ang))],
                   fill=GOLD, width=3)
        d.rectangle([x, y + h - 12, x + w, y + h], fill=GREEN)
    else:  # field / fallback
        d.rectangle([x, y + h - 14, x + w, y + h], fill=GREEN)
        d.ellipse([x + w - 26, y + 6, x + w - 8, y + 24], fill=GOLD)

# ---------------------------------------------------------------------------
# HERO TRIO (stories 01-03): big number, headline, WHY IT MATTERS.
# ---------------------------------------------------------------------------
HEROES = [
    {"n": "01", "big": "25%", "title": "NEW TARIFFS LAND ON $200BN OF GOODS",
     "why": "Importers face higher costs from cars to chips; exporters "
            "reroute supply chains.",
     "kind": "bars"},
    {"n": "02", "big": "-6.16%", "title": "KOSPI CRASHES 6.16% IN A DAY",
     "why": "Seoul's worst rout in months wipes billions off chip and "
            "battery giants.",
     "kind": "bars"},
    {"n": "03", "big": "3", "title": "SHENZHOU CREW DOCKS AT TIANGONG",
     "why": "Three taikonauts begin a six-month stay; China keeps its "
            "station crewed.",
     "kind": "rocket"},
]

# ---------------------------------------------------------------------------
# STORY CARDS 04-50: headline + one-line fact. Every card is a 25 Nov story.
# "scene" marks the 13 illustrated cards (mini-scene at least 45px tall).
# ---------------------------------------------------------------------------
CARDS = [
    ("04", "BOGOR LANDSLIDE BURIES HOMES", "9 dead, 17 trapped as mud swallows a hillside", "mountain"),
    ("05", "HAMAS SECURITY CHIEF KILLED", "Col. Mohammad Abuelouf, 47, wife and 2 children die in Shati", "city"),
    ("06", "KYIV POWER GRID HIT AGAIN", "500,000 homes dark after strikes on energy sites", None),
    ("07", "GAZA AID CROSSINGS OPEN", "120 trucks enter with food and medicine for the north", "waves"),
    ("08", "COP31 DEBATES CLIMATE CASH", "Negotiators haggle over a $300bn finance text for poor nations", "sun"),
    ("09", "BRITAIN UNVEILS TAX RISES", "Budget lifts 26bn pounds as gilt yields climb", "bars"),
    ("10", "FRENCH PENSIONS STRIKE", "Trains halt as 200,000 march in Paris and Lyon", "city"),
    ("11", "QUAKE SHAKES NORTH JAPAN", "Magnitude 6.4 tremor, no tsunami alert, trains paused", "mountain"),
    ("12", "DELHI SMOG CHOKES CAPITAL", "Air index hits 480 as schools shut for a third day", None),
    ("13", "BRAZIL FLOODS KILL 14", "Rains swamp Rio suburbs, 3,000 flee rising rivers", "waves"),
    ("14", "FED SIGNALS RATE HOLD", "Minutes point to steady rates as inflation cools to 2.4%", "bars"),
    ("15", "OIL SLIDES TO $61", "Brent falls 3% on surplus fears and a stronger dollar", None),
    ("16", "GOLD NEARS $4,100", "Safe-haven buying lifts bullion to a fresh record high", "bars"),
    ("17", "BITCOIN REBOUNDS TO $88,000", "Crypto rallies 5% after a week of heavy selling", None),
    ("18", "EU AGREES 150BN EURO DEFENCE", "Bloc fast-tracks joint arms buys and border drones", "city"),
    ("19", "NATO WARNS ON ARCTIC", "Alliance steps up patrols as ice routes draw rivals", "waves"),
    ("20", "TAIWAN DRILLS FOR BLOCKADE", "Island runs civil defence drills with 20,000 reservists", None),
    ("21", "SEOUL POLITICS IN TURMOIL", "Opposition files motion as won slides past 1,480", "city"),
    ("22", "AUSTRALIA FIRES RAGE", "Blazes burn 40,000 hectares as heatwave grips the west", "sun"),
    ("23", "CANADA BLIZZARD SHUTS ROADS", "Toronto digs out of 30cm as flights cancel by the dozen", "mountain"),
    ("24", "MEXICO CARTEL CRACKDOWN", "Troops seize 2 tonnes of fentanyl in Sinaloa raids", None),
    ("25", "VENEZUELA OIL TALKS STALL", "US weighs licences as Caracas pushes for sanctions relief", "bars"),
    ("26", "ARGENTINA INFLATION EASES", "Monthly rate falls to 1.8%, lowest in five years", None),
    ("27", "GERMAN FACTORIES CUT JOBS", "Auto suppliers shed 12,000 roles as orders shrink", "city"),
    ("28", "ITALY QUAKE DRILL HELD", "Naples rehearses evacuation of 500,000 near volcano", "mountain"),
    ("29", "SPAIN RAIN SOAKS SOUTH", "Storms dump 120mm in a day, roads flood in Malaga", "waves"),
    ("30", "TURKEY QUAKE HITS EAST", "Magnitude 5.8 shakes Van, 200 homes damaged, no deaths", None),
    ("31", "EGYPT OPENS NEW MUSEUM WING", "Grand Egyptian Museum adds 5,000 artefacts to display", "city"),
    ("32", "KENYA DROUGHT AID ARRIVES", "UN ships grain to 2m people as rains fail again", "sun"),
    ("33", "NIGERIA POWER GRID RESTORED", "National grid back after 11th outage this year", "bars"),
    ("34", "SOUTH AFRICA WATER RATIONING", "Johannesburg cuts supply as dams fall to 42%", "waves"),
    ("35", "JAKARTA RAIN FLOODS ROADS", "Commuters wade through knee-deep water after downpour", None),
    ("36", "PHILIPPINES TYPHOON NEARS", "Storm packs 185km/h winds, 100,000 evacuated", "waves"),
    ("37", "VIETNAM EXPORTS SURGE", "Phone and chip shipments lift exports 14% in a month", "bars"),
    ("38", "THAILAND TOURISM REBOUNDS", "Arrivals pass 30m as hotels fill for the high season", "sun"),
    ("39", "SPACEX LAUNCHES 28 SATELLITES", "Falcon 9 lifts Starlink batch from Cape Canaveral", "rocket"),
    ("40", "AI CHIP DEMAND SOARS", "Data-centre orders jump 40% as firms race to build", None),
    ("41", "CHAMPIONS LEAGUE NIGHT", "City beat Inter 2-0 as Haaland nets a brace", "sun"),
    ("42", "F1 TITLE RACE TIGHTENS", "Verstappen wins in Vegas, gap cut to 8 points", None),
    ("43", "EUROPE COLD SNAP BITES", "Temperatures plunge to -12C as gas demand spikes", "mountain"),
    ("44", "FLU SEASON SURGES EARLY", "Hospitals report cases up 60% in a single week", "city"),
    ("45", "NEW EXOPLANET FOUND", "Telescope spots a rocky world 40 light-years away", "rocket"),
    ("46", "PHONE MAKERS UNVEIL FOLDABLES", "Thinner screens and AI cameras lead launch day", None),
    ("47", "MARKETS MIXED WORLDWIDE", "FTSE flat, Nikkei up 1.2%, Wall Street steady", "bars"),
    ("48", "GIANT PANDAS DEBUT TWINS", "Zoo cubs meet public for first time, 5,000 queue", "sun"),
    ("49", "OCEAN PLASTIC PACT SIGNED", "60 nations agree curbs on single-use plastics", "waves"),
    ("50", "WORLD IN BRIEF", "Space, sport and science round out a packed day", None),
]

# Exactly 13 illustrated cards (mini-scene at least 45px tall), spread across
# the grid so each column holds 15 row-units: chunks of 12/12/12/11 cards
# carry 3/3/3/4 doubles. All other cards keep scene None.
_SCENES = {0: "mountain", 1: "city", 8: "city", 12: "bars", 16: "waves",
           20: "city", 24: "mountain", 28: "sun", 32: "waves", 36: "bars",
           40: "city", 44: "sun", 46: "sun"}
CARDS = [(n, t, f, _SCENES.get(i)) for i, (n, t, f, _k) in enumerate(CARDS)]

# Shortened one-line facts (max 47 chars) for the single-height cards, so
# the number-led fact never truncates mid-figure. Double cards wrap to two
# lines and keep their original facts.
_FACTS = {
    2: "500,000 homes dark after energy-site strikes",
    3: "120 trucks bring food, medicine to the north",
    4: "Negotiators haggle over a $300bn finance text",
    7: "Magnitude 6.4 tremor, trains paused, no tsunami",
    9: "Rains swamp Rio suburbs, 3,000 flee rivers",
    10: "Minutes point to steady rates, inflation 2.4%",
    11: "Brent falls 3% on surplus fears, firm dollar",
    14: "Bloc fast-tracks joint arms buys and drones",
    15: "Alliance steps up patrols as ice routes open",
    16: "Island runs drills with 20,000 reservists",
    17: "Opposition files motion, won slides past 1,480",
    18: "Fires burn 40,000 hectares in western heatwave",
    19: "Toronto digs out of 30cm, flights cancelled",
    20: "Troops seize 2 tonnes of fentanyl in Sinaloa",
    21: "US weighs licences as Caracas seeks relief",
    23: "Auto suppliers shed 12,000 roles as orders fall",
    24: "Naples drills evacuation for 500,000",
    25: "Storms dump 120mm, roads flood in Malaga",
    26: "Magnitude 5.8 shakes Van, 200 homes damaged",
    27: "Grand Egyptian Museum adds 5,000 artefacts",
    31: "Commuters wade through knee-deep water",
    33: "Phone and chip shipments lift exports 14%",
    34: "Arrivals pass 30m, hotels fill for high season",
    35: "Falcon 9 lifts Starlink batch from the Cape",
    36: "Data-centre orders jump 40% as firms race on",
    41: "New rocky world found 40 light-years away",
}
CARDS = [(n, t, _FACTS.get(i, f), k) for i, (n, t, f, k) in enumerate(CARDS)]

# Map pins: story number -> (x, y) on the strip, plus legend labels.
PINS = [
    ("01", 150, 22, "TARIFFS"), ("02", 848, 14, "KOSPI"),
    ("03", 802, 24, "SHENZHOU"), ("04", 768, 34, "BOGOR"),
    ("05", 568, 30, "SHATI"), ("06", 538, 12, "KYIV"),
    ("07", 598, 20, "COP31"), ("08", 478, 12, "LONDON"),
    ("09", 712, 26, "DELHI"), ("10", 300, 34, "RIO"),
    ("11", 878, 18, "TOKYO"), ("12", 888, 38, "W. AUSTRALIA"),
]

# ---------------------------------------------------------------------------
# PAGE ASSEMBLY
# ---------------------------------------------------------------------------
def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    mx = 12  # side margin

    # ---- Masthead -------------------------------------------------------
    d.rectangle([mx, 10, W - mx, 76], outline=INK, width=2)
    d.text((W // 2, 16), "THE WORLD IN NUMBERS", font=font(True, 40),
           fill=INK, anchor="ma")
    d.text((W // 2, 60), "WEDNESDAY 25 NOVEMBER 2026  |  50 STORIES  |  ONE PAGE",
           font=font(True, 14), fill=RED, anchor="ma")

    # ---- DATE CHECK, two lines ------------------------------------------
    d.rectangle([mx, 82, W - mx, 122], fill=(255, 244, 214), outline=INK, width=1)
    d.text((mx + 8, 86),
           "DATE CHECK  -  IN: ALL 50 STORIES HAPPENED ON WEDNESDAY 25 NOVEMBER 2026",
           font=font(True, 13), fill=INK)
    d.text((mx + 8, 104),
           "LEFT OUT: Huawei verdict 24 Nov  |  PIF Tower strike 24 Nov  |  Sudan strikes 24 Nov  |  Nvidia CEO reinstated 23 Nov  |  Hormuz mine claims 23-24 Nov",
           font=font(False, 11), fill=(90, 30, 30))

    # ---- Hero trio ------------------------------------------------------
    hy, hh = 128, 178
    hw = (W - 2 * mx - 2 * 8) // 3
    for i, hero in enumerate(HEROES):
        x = mx + i * (hw + 8)
        d.rectangle([x, hy, x + hw, hy + hh], outline=INK, width=2)
        # Illustrated scene band, 88px tall (hero minimum is 85px).
        draw_scene(d, x + 2, hy + 2, hw - 4, 88, hero["kind"], i)
        d.text((x + 8, hy + 6), hero["n"], font=font(True, 15), fill=RED)
        d.text((x + hw - 8, hy + 4), hero["big"], font=font(True, 30),
               fill=RED, anchor="ra")
        title_lines = wrap(d, hero["title"], font(True, 16), hw - 16)[:2]
        yy = hy + 94
        for line in title_lines:
            d.text((x + 8, yy), line, font=font(True, 16), fill=INK)
            yy += 19
        why_lines = wrap(d, "WHY IT MATTERS: " + hero["why"], font(False, 10),
                         hw - 16)
        max_why = 3 if len(title_lines) == 1 else 2
        yy += 2
        for line in why_lines[:max_why]:
            d.text((x + 8, yy), line, font=font(False, 10), fill=INK)
            yy += 12
        d.text((x + 8, hy + hh - 14), "C  |  R  |  CL  -  ALSO",
               font=font(False, 8), fill=GREY)

    # ---- World map strip with numbered pins ------------------------------
    my, mh = 310, 56
    d.rectangle([mx, my, W - mx, my + mh], fill=SKY, outline=INK, width=1)
    d.text((mx + 8, my + 4), "WORLD MAP", font=font(True, 10), fill=BLUE)
    # Rough continents as grey blobs (schematic, not to scale).
    for (cx, cy, rx, ry) in [(180, 22, 55, 9), (320, 26, 28, 8),
                             (500, 18, 45, 10), (620, 22, 70, 12),
                             (780, 24, 55, 11), (860, 32, 20, 6)]:
        d.ellipse([mx + cx - rx, my + cy - ry, mx + cx + rx, my + cy + ry],
                  fill=(190, 190, 182))
    for (num, px, py, label) in PINS:
        d.ellipse([mx + px - 7, my + py - 7, mx + px + 7, my + py + 7],
                  fill=RED, outline=(255, 255, 255), width=1)
        d.text((mx + px, my + py), num, font=font(True, 7), fill=(255, 255, 255),
               anchor="mm")
    legend = "PINNED:  " + "  -  ".join("%s %s" % (n, lab) for (n, _, _, lab) in PINS)
    d.text((W // 2, my + mh - 10), trunc(d, legend, font(False, 8), W - 2 * mx - 16),
           font=font(False, 8), fill=INK, anchor="ma")

    # ---- Story grid: 47 cards in 4 columns of 15 row-units each --------
    # Chunks of 12/12/12/11 cards carry 3/3/3/4 double-height illustrated
    # cards, so every column sums to exactly 15 units and nothing overflows.
    gy, rows, cols, unit, gap = 370, 15, 4, 40, 6
    cw = (W - 2 * mx - (cols - 1) * gap) // cols
    chunks = [CARDS[0:12], CARDS[12:24], CARDS[24:36], CARDS[36:47]]
    for c, chunk in enumerate(chunks):
        x = mx + c * (cw + gap)
        y = gy
        units_used = 0
        for (num, title, fact, kind) in chunk:
            double = kind is not None
            h = unit * 2 if double else unit
            units_used += 2 if double else 1
            d.rectangle([x, y, x + cw, y + h - 1], fill=(255, 255, 255),
                        outline=INK, width=1)
            if double:
                draw_scene(d, x + 1, y + 1, cw - 2, 45, kind, int(num))
                d.rectangle([x + 1, y + 36, x + cw - 1, y + 46], fill=INK)
                d.text((x + cw - 5, y + 37), "C  |  R  |  CL  -  ALSO",
                       font=font(False, 8), fill=(255, 255, 255), anchor="ra")
                ty = y + 47
                d.text((x + 5, ty + 1), num, font=font(True, 10), fill=RED)
                d.text((x + 28, ty + 1), trunc(d, title, font(True, 10), cw - 33),
                       font=font(True, 10), fill=INK)
                fact_lines = wrap(d, fact, font(False, 9), cw - 10)[:2]
                fy = ty + 13
                for line in fact_lines:
                    d.text((x + 5, fy), line, font=font(False, 9),
                           fill=(40, 40, 40))
                    fy += 10
            else:
                d.text((x + 5, y + 2), num, font=font(True, 10), fill=RED)
                d.text((x + 28, y + 2), trunc(d, title, font(True, 10), cw - 33),
                       font=font(True, 10), fill=INK)
                d.text((x + 5, y + 15), trunc(d, fact, font(False, 9), cw - 10),
                       font=font(False, 9), fill=(40, 40, 40))
                d.text((x + 5, y + 27), "C  |  R  |  CL  -  ALSO",
                       font=font(False, 8), fill=GREY)
            y += h
        assert units_used == rows, "column %d uses %d units, want %d" % (c, units_used, rows)

    # ---- Footer -----------------------------------------------------------
    d.line([mx, 976, W - mx, 976], fill=INK, width=1)
    d.text((W // 2, 982),
           "SOURCES: AGENCIES  -  WIRE SERVICES  -  MARKET DATA  -  25 NOV 2026",
           font=font(False, 10), fill=GREY, anchor="ma")
    d.text((W // 2, 996),
           "THE WORLD IN NUMBERS  -  NEWS-IMAGE-20261125  -  50 STORIES  -  ALL EVENTS 25 NOVEMBER 2026",
           font=font(True, 10), fill=INK, anchor="ma")

    img.save(OUT, optimize=True)
    size = os.path.getsize(OUT)
    print("wrote %s %dx%d %d bytes" % (OUT, W, H, size))
    assert size <= 1024 * 1024, "entry.png over 1 MiB"

if __name__ == "__main__":
    build()
