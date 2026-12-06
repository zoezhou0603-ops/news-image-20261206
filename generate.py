#!/usr/bin/env python3
"""Draw the 6 December 2026 world-news front page (1024x1024 PNG).

Self-contained: uses only the Python standard library plus Pillow, and
fonts bundled in fonts/ next to this file (DejaVu, freely licensed).
No network, no clock, no randomness: the same input always produces
the same bytes.

News facts (as reported on 6 December 2026):
- The US military executed Fort Hood gunman Nidal Hasan by firing squad
  on Saturday 5 Dec -- the first US military execution since 1961.
- The week ahead: FOMC meets Tue-Wed 8-9 Dec, a 25bp hike still expected
  despite the jobs miss; US CPI Thursday; RBA meets Tue 8 Dec, expected
  to hold at 4.85%.
- Russian daytime strikes on Kyiv killed at least 15 in two days; the
  German embassy and the British ambassador's residence were damaged.
- Gambians voted on Saturday by dropping glass marbles into drums;
  President Adama Barrow seeks a third term.
- Iran claims tankers hit mines in the Strait of Hormuz (unverified);
  the US does not need a peace deal with Iran, the CIA director says.
- Death toll from the Reko Diq mine attack in Pakistan rose to 8;
  about 20 hostages including two Australians.
- Storms swamped displaced-persons camps in Gaza; another storm bears down.
- Markets (Friday's close): Dow -0.8%, S&P 500 -1.5%, Nasdaq -2.4%,
  Nvidia -7 to -8%, Brent $91.63, WTI $83.15, gold ~$3,800, AUD/USD 0.6584.
"""

import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (250, 246, 236)
INK = (20, 20, 20)
RED = (163, 22, 33)
NAVY = (20, 33, 61)
GREY = (110, 108, 100)
LIGHT_RULE = (180, 175, 160)

_HERE = os.path.dirname(os.path.abspath(__file__))


def _font(name, size):
    """Load a bundled font, falling back to system DejaVu, then default."""
    candidates = [
        os.path.join(_HERE, "fonts", name),
        os.path.join("/usr/share/fonts/truetype/dejavu", name),
    ]
    for path in candidates:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default(size)


SERIF_B = lambda s: _font("DejaVuSerif-Bold.ttf", s)
SERIF = lambda s: _font("DejaVuSerif.ttf", s)
SANS = lambda s: _font("DejaVuSans.ttf", s)
SANS_B = lambda s: _font("DejaVuSans-Bold.ttf", s)


def wrap(draw, text, font, max_w):
    """Greedy word wrap; returns a list of lines fitting max_w."""
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=font) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(draw, x, y, text, font, max_w, fill=INK, leading=1.28):
    """Draw a wrapped paragraph; returns the y just below it."""
    for line in wrap(draw, text, font, max_w):
        draw.text((x, y), line, font=font, fill=fill)
        y += int(font.size * leading)
    return y


def rule(draw, x0, y, x1, width=2, fill=INK):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


def draw_page(path):
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    MX = 36  # side margin
    RX = W - MX

    # ---------- Masthead ----------
    mast = SERIF_B(96)
    title = "THE WORLD"
    tw = d.textlength(title, font=mast)
    d.text(((W - tw) / 2, 22), title, font=mast, fill=INK)
    rule(d, MX, 138, RX, 3)
    # date bar
    d.rectangle([MX, 148, RX, 184], fill=INK)
    date_font = SANS_B(25)
    date_txt = "SUNDAY,  6 DECEMBER 2026"
    dw = d.textlength(date_txt, font=date_font)
    d.text(((W - dw) / 2, 153), date_txt, font=date_font, fill=PAPER)
    d.text((MX, 192), "THE DAY IN ONE PAGE", font=SANS_B(17), fill=GREY)
    d.text((RX - d.textlength("WORLD NEWS", font=SANS_B(17)), 192),
           "WORLD NEWS", font=SANS_B(17), fill=GREY)
    rule(d, MX, 216, RX, 2)

    # ---------- Lead story: Fort Hood firing squad ----------
    y = 232
    d.text((MX, y), "UNITED STATES  \u2022  JUSTICE", font=SANS_B(19), fill=RED)
    y += 28
    d.text((MX, y), "FIRST FIRING SQUAD", font=SERIF_B(50), fill=INK)
    y += 58
    d.text((MX, y), "IN 65 YEARS", font=SERIF_B(50), fill=INK)
    y += 60
    y = para(d, MX, y,
             "The US military executed Fort Hood gunman Nidal Hasan by "
             "firing squad on Saturday \u2014 the first military execution "
             "since 1961.",
             SERIF(28), 640)
    y += 6
    y = para(d, MX, y,
             "Hasan killed 13 people in the 2009 attack. The execution "
             "ends a 16-year wait for the victims' families.",
             SANS(19), 640)

    # week-ahead box (right of lead text)
    cx, cy = 700, 260
    d.text((cx, cy), "THE WEEK AHEAD", font=SANS_B(17), fill=GREY)
    cy += 28
    for line in ["FOMC Tue\u2013Wed: 25bp hike",
                 "still expected",
                 "US CPI Thursday",
                 "RBA Tue: hold at 4.85%"]:
        d.text((cx, cy), line, font=SANS_B(17), fill=INK)
        cy += 25

    y += 10
    rule(d, MX, y, RX, 2)
    y += 14

    # ---------- Second row: two columns ----------
    row_top = y
    col_w = 452
    ends = []
    # left: Kyiv
    x = MX
    d.text((x, row_top), "KYIV", font=SANS_B(19), fill=RED)
    y2 = para(d, x, row_top + 30, "Daytime strikes kill 15 in two days",
              SERIF_B(30), col_w)
    y2 = para(d, x, y2 + 4,
              "Russian missiles hit the capital; the German embassy and "
              "the British ambassador's residence were damaged.",
              SANS(20), col_w)
    ends.append(y2)
    # right: Gambia
    x = MX + 500
    d.text((x, row_top), "GAMBIA", font=SANS_B(19), fill=RED)
    y2 = para(d, x, row_top + 30, "A vote cast with glass marbles",
              SERIF_B(30), col_w)
    y2 = para(d, x, y2 + 4,
              "Gambians dropped marbles into drums on Saturday; President "
              "Adama Barrow seeks a third term.",
              SANS(20), col_w)
    ends.append(y2)

    y = max(ends) + 10
    rule(d, MX, y, RX, 2)
    y += 14

    # ---------- Third row: three short items ----------
    row_top = y
    items = [
        ("HORMUZ STANDOFF",
         "Iran claims tankers hit mines in the strait; the US says no "
         "peace deal with Tehran is needed."),
        ("REKO DIQ TOLL RISES",
         "The death toll from the Pakistan mine attack reaches 8; about "
         "20 hostages include two Australians."),
        ("GAZA STORM",
         "Storms swamp displaced-persons camps; another storm bears down "
         "on 220,000 Palestinians."),
    ]
    col_w = 296
    ends = []
    for i, (kick, text) in enumerate(items):
        x = MX + i * (col_w + 16)
        d.text((x, row_top), kick, font=SANS_B(18), fill=RED)
        ends.append(para(d, x, row_top + 28, text, SANS(19), col_w))
    y = max(ends) + 10
    rule(d, MX, y, RX, 1, fill=LIGHT_RULE)
    y += 8
    y = para(d, MX, y,
             "ALSO:  Trump names Mike Waltz press secretary  \u2022  UNESCO "
             "lists henna as heritage  \u2022  China visa-free to 2028",
             SANS(17), RX - MX)
    y += 6

    # ---------- Markets strip ----------
    d.rectangle([MX, y, RX, y + 48], fill=NAVY)
    mkt = SANS_B(17)
    mtxt = ("FRI CLOSE:  Dow -0.8%   S&P -1.5%   Nasdaq -2.4%   Brent $91.63   "
            "Gold $3,800   AUD/USD 0.6584")
    mw = d.textlength(mtxt, font=mkt)
    d.text(((W - mw) / 2, y + 13), mtxt, font=mkt, fill=(255, 255, 255))
    y += 48 + 6

    # ---------- Footer ----------
    rule(d, MX, y, RX, 1, fill=LIGHT_RULE)
    foot = SANS(15)
    ftxt = "THE WORLD IN ONE PAGE  \u2014  6 DECEMBER 2026"
    fw = d.textlength(ftxt, font=foot)
    d.text(((W - fw) / 2, y + 9), ftxt, font=foot, fill=GREY)

    img.save(path, format="PNG", optimize=True)
    return path


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "/output/entry.png"
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    draw_page(out)
    print(f"wrote {out} ({os.path.getsize(out)} bytes)")


if __name__ == "__main__":
    main()
