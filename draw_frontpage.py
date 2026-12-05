#!/usr/bin/env python3
"""THE WORLD TODAY -- Saturday, December 5, 2026.

A single-file Pillow front page that sums up 5 December 2026's world news
in one 1024x1024 image. Deterministic: no timestamps, no randomness, no
network access. Run with `python3 main.py`; writes /output/entry.png
(1024x1024, RGB, <= 1 MiB) with mode 0644.
"""

import os
import textwrap

from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------- canvas
W, H = 1024, 1024
MARGIN = 34
PAPER = (247, 243, 233)      # warm newsprint
INK = (18, 18, 18)          # near-black
RED = (158, 24, 24)         # masthead accent / kicker red
GREY = (96, 94, 88)         # datelines, captions
RULE = (60, 58, 52)         # hairline rules
LIGHT_RULE = (178, 172, 158)
CHART_BG = (238, 234, 222)
CHART_LINE = (158, 24, 24)
CHART_GRID = (205, 199, 184)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


SERIF = "DejaVuSerif.ttf"
SERIF_B = "DejaVuSerif-Bold.ttf"
SERIF_I = "DejaVuSerif.ttf"  # no italic face ships; regular serif stands in
SANS = "DejaVuSans.ttf"
SANS_B = "DejaVuSans-Bold.ttf"


def text_width(draw, s, f):
    return draw.textlength(s, font=f)


def wrap(draw, s, f, max_w):
    """Greedy word wrap returning a list of lines that fit max_w."""
    words = s.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if text_width(draw, trial, f) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(draw, x, y, s, f, max_w, leading, fill=INK, justify=False):
    """Draw a wrapped paragraph; returns the y just below the last line."""
    lines = wrap(draw, s, f, max_w)
    for i, line in enumerate(lines):
        if justify and i < len(lines) - 1 and " " in line:
            # spread extra space across the words of a full line
            words = line.split(" ")
            gaps = len(words) - 1
            extra = max_w - text_width(draw, line, f)
            if gaps > 0 and extra > 0:
                step = extra / gaps
                cx = x
                for w in words:
                    draw.text((cx, y), w, font=f, fill=fill)
                    cx += text_width(draw, w + " ", f) + step
                y += leading
                continue
        draw.text((x, y), line, font=f, fill=fill)
        y += leading
    return y


def rule(draw, x0, y, x1, width=1, fill=RULE):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


def kicker(draw, x, y, s, size=15):
    f = font(SANS_B, size)
    draw.text((x, y), s.upper(), font=f, fill=RED)
    return y + size + 6


def headline(draw, x, y, s, f, max_w, leading):
    lines = wrap(draw, s, f, max_w)
    for line in lines:
        draw.text((x, y), line, font=f, fill=INK)
        y += leading
    return y


def dateline(draw, x, y, s, size=13):
    f = font(SANS_B, size)
    draw.text((x, y), s.upper(), font=f, fill=GREY)
    return y + size + 4


def byline(draw, x, y, s, size=13):
    f = font(SERIF_I, size)
    draw.text((x, y), s, font=f, fill=GREY)
    return y + size + 6


def tagged_para(draw, x, y, tag, body, tag_f, body_f, max_w, leading,
                gap=6):
    """Brief item: red bold tag inline at the start of the first line."""
    prefix = tag + " — "
    tag_w = draw.textlength(prefix, font=tag_f)
    words = body.split()
    lines, cur, limit = [], "", max_w - tag_w
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=body_f) <= limit or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur, limit = word, max_w
    if cur:
        lines.append(cur)
    draw.text((x, y), prefix, font=tag_f, fill=RED)
    draw.text((x + tag_w, y), lines[0], font=body_f, fill=INK)
    yy = y + leading
    for line in lines[1:]:
        draw.text((x, yy), line, font=body_f, fill=INK)
        yy += leading
    return yy + gap


# ------------------------------------------------------------------ page
img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)

# ---- top strap: edition line -------------------------------------------
strap = "SATURDAY, DECEMBER 5, 2026  |  WORLD EDITION  |  No. 339  |  PRICE: ONE HEADLINE"
d.text((MARGIN, 22), strap, font=font(SANS_B, 13), fill=GREY)
rule(d, MARGIN, 46, W - MARGIN, 2)

# ---- masthead ------------------------------------------------------------
mast = font(SERIF_B, 74)
title = "THE WORLD TODAY"
tw = d.textlength(title, font=mast)
d.text(((W - tw) / 2, 56), title, font=mast, fill=INK)
rule(d, MARGIN, 148, W - MARGIN, 3)
rule(d, MARGIN, 153, W - MARGIN, 1)

tag = "All the news that fits on one page  —  Saturday, December 5, 2026"
tagf = font(SERIF_I, 17)
ttw = d.textlength(tag, font=tagf)
d.text(((W - ttw) / 2, 162), tag, font=tagf, fill=GREY)
rule(d, MARGIN, 192, W - MARGIN, 1)

# ---- LEAD: Bitcoin below $50,000 ----------------------------------------
LX, LW = MARGIN, 620
y = 206
y = kicker(d, LX, y, "Lead  ·  Markets in turmoil")
y = headline(d, LX, y, "Bitcoin crashes below $50,000",
             font(SERIF_B, 42), LW, 48)
y = headline(d, LX, y, "as quantum fears rattle crypto",
             font(SERIF_B, 27), LW, 32)
y = dateline(d, LX, y + 2, "New York  —  Friday, December 4")
y = byline(d, LX, y, "By the Markets Desk")
lead1 = ("Bitcoin fell below $50,000 on Friday for the first time since "
         "August 2024, trading between about $48,200 and $49,800 as a "
         "broad sell-off swept digital assets.")
lead2 = ("The coin dropped roughly 7–10% on the day and 15–18% on the "
         "week, leaving it about 60% below its October 2025 all-time "
         "high near $126,000.")
y = para(d, LX, y + 2, lead1, font(SERIF, 17), LW, 23, justify=True)
y = para(d, LX, y + 4, lead2, font(SERIF, 17), LW, 23, justify=True)
y = para(d, LX, y + 6,
         "The trigger was a Dec. 2 warning from the U.S. National "
         "Security Agency: AI advances could hasten the day quantum "
         "computers break today's encryption. Coinbase chief Brian "
         "Armstrong called the moment \"Code Red\" for the industry.",
         font(SERIF, 17), LW, 23, justify=True)

# ---- mini chart: BTC price path Oct 2025 -> Dec 5 2026 ------------------
cy0, cy1 = y + 22, y + 102
cx0, cx1 = LX, LX + LW
d.text((cx0, cy0 - 16), "BITCOIN PRICE  ·  OCT 2025 – DEC 5, 2026",
       font=font(SANS_B, 11), fill=GREY)
d.rectangle([cx0, cy0, cx1, cy1], fill=CHART_BG, outline=LIGHT_RULE)
# gridlines + labels
for frac, lab in ((0.0, "$126k"), (0.5, "$88k"), (1.0, "$50k")):
    gy = cy0 + 10 + frac * (cy1 - cy0 - 20)
    d.line([(cx0 + 8, gy), (cx1 - 8, gy)], fill=CHART_GRID, width=1)
    d.text((cx0 + 12, gy - 16), lab, font=font(SANS, 11), fill=GREY)
# price path: Oct 2025 peak ~126k, slide to ~50k, Friday plunge to ~48k
pts = [(0.00, 0.06), (0.18, 0.16), (0.38, 0.30), (0.58, 0.42),
       (0.74, 0.55), (0.86, 0.66), (0.94, 0.80), (1.00, 0.94)]
path = []
for fx, fy in pts:
    px = cx0 + 14 + fx * (cx1 - cx0 - 28)
    py = cy0 + 10 + fy * (cy1 - cy0 - 20)
    path.append((px, py))
d.line(path, fill=CHART_LINE, width=3, joint="curve")
d.ellipse([path[-1][0] - 4, path[-1][1] - 4,
           path[-1][0] + 4, path[-1][1] + 4], fill=CHART_LINE)
d.text((cx1 - 168, cy1 - 58), "≈ $48,200",
       font=font(SANS_B, 13), fill=RED)
lead_bottom = cy1 + 12

# ---- RIGHT COLUMN: Fort Hood + the day in brief --------------------------
RX = LX + LW + 26
RW = W - MARGIN - RX
ry = 206
ry = kicker(d, RX, ry, "Justice  ·  Fort Hood")
ry = headline(d, RX, ry, "Firing squad execution set for today",
              font(SERIF_B, 24), RW, 28)
ry = dateline(d, RX, ry + 2, "Fort Hood, Texas  —  1 p.m. CT")
ry = para(d, RX, ry + 2,
          "Nidal Hasan, convicted of the 2009 attack that killed 13, "
          "is to be executed by firing squad at Fort Hood today at "
          "1 p.m. Central Time.",
          font(SERIF, 15), RW, 21, justify=True)
ry = para(d, RX, ry + 4,
          "The Supreme Court declined on Friday to halt it — the "
          "first U.S. military execution since 1961, and the first "
          "by firing squad since WWII.",
          font(SERIF, 15), RW, 21, justify=True)
rule(d, RX, ry + 8, W - MARGIN, 1)
ry += 20

# ---- the day in brief ----------------------------------------------------
ry = kicker(d, RX, ry, "The day in brief")
briefs = [
    ("CENTCOM", "U.S. forces destroyed a second Iranian drone boat "
     "laying mines Dec. 3; the main channel stays mine-free."),
    ("INDIA", "RBI raised its repo rate 50bp to 6%; parliament passed "
     "the delimitation bill — 33% women's reservation."),
    ("CHESS", "World Championship game 9 drawn; Sindarov leads "
     "Gukesh 5.5–3.5."),
    ("HONG KONG", "Activist Joshua Wong appeals a 10-year sentence."),
    ("GAZA", "Floods swamped camps for displaced people."),
]
for tag_s, body_s in briefs:
    ry = tagged_para(d, RX, ry, tag_s, body_s,
                     font(SANS_B, 12), font(SERIF, 13), RW, 18)
right_bottom = ry

# ---- BOTTOM BAND: four stories across ------------------------------------
band_y = max(lead_bottom, right_bottom) + 12
rule(d, MARGIN, band_y, W - MARGIN, 2)
band_y += 14
CW = 225
GUT = 18
stories = [
    ("PAKISTAN", "Hostages seized at Reko Diq mine",
     "Militants attacked Barrick's Reko Diq copper-gold mine camp on "
     "Dec. 4, taking hostages including foreigners. A security "
     "operation is under way; numbers are unconfirmed."),
    ("CUBA", "Leaflets over Havana",
     "A small plane dropped leaflets calling for free elections over "
     "Havana on Dec. 4. A Cuban L-39 jet then flew low over the city. "
     "Díaz-Canel condemned the airspace violation. The plane, "
     "suspected to be a Canadian-registered ultralight seaplane, "
     "later landed in Florida. Unclaimed."),
    ("RUSSIA", "Blast at Sarov nuclear centre kills 5",
     "An ammunition blast at Russia's largest nuclear research centre "
     "in Sarov on Dec. 5 killed five people. Officials say there is "
     "no radiation risk."),
    ("UKRAINE", "Strikes kill 25; Kyiv embassy hit",
     "Russian strikes on Dec. 4–5 killed 25 people and damaged the "
     "German embassy building in central Kyiv. Germany summoned the "
     "Russian ambassador."),
]
for i, (tag_s, head_s, body_s) in enumerate(stories):
    cx = MARGIN + i * (CW + GUT)
    cy = band_y
    cy = kicker(d, cx, cy, tag_s, size=13)
    cy = headline(d, cx, cy, head_s, font(SERIF_B, 18), CW, 21)
    cy = para(d, cx, cy + 3, body_s, font(SERIF, 12), CW, 16)
    if i < 3:
        d.line([(cx + CW + GUT // 2, band_y),
                (cx + CW + GUT // 2, band_y + 168)],
               fill=LIGHT_RULE, width=1)

# ---- footer --------------------------------------------------------------
rule(d, MARGIN, H - 44, W - MARGIN, 1)
foot = ("THE WORLD TODAY  ·  Saturday, December 5, 2026  ·  Bitcoin's "
        "fall, a firing squad at Fort Hood, hostages in Pakistan, "
        "leaflets over Havana — one page, one day.")
ff = font(SANS, 12)
fw = d.textlength(foot, font=ff)
d.text(((W - fw) / 2, H - 36), foot, font=ff, fill=GREY)

# ---- save ----------------------------------------------------------------
# Entry image lives next to this script in the repo directory.
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")


def main():
    with open(OUT, "wb") as fh:
        img.save(fh, format="PNG")
    os.chmod(OUT, 0o644)


if __name__ == "__main__":
    main()



